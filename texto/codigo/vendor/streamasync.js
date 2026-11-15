let stream = (() => {

    let events = {};
    let closeListeners = [];

    stream.addEventType = (eventKey, bind, unbind) => {
        if (eventKey in events) {
            throw new Error("Event type " + eventKey + " was already added");
        }
        events[eventKey] = { bind, unbind };
    }

    class IntervalEvent extends Event {
        constructor() {
            super("IntervalEvent");
        }
    }

    stream.addEventType("interval", (spec, cb) => {
        let id = setInterval(() => { cb(new IntervalEvent()) }, spec.interval);
        return { interval: id };
    }, (spec) => {
        clearInterval(spec.interval);
    });

    stream.addEventType("addListener", (spec, cb) => {
        spec.addListener(cb);
        if ("removeListener" in spec) return { addListener: spec.removeListener, listener: cb };
        return null; // no unbind
    }, (spec) => {
        spec.addListener(spec.listener);
    });

    stream.addEventType("addEventListener", (spec, cb) => {
        spec.addEventListener.addEventListener(spec.event, cb);
        if ("removeEventListener" in spec) return { addEventListener: spec.removeEventListener, event: spec.event, listener: cb };
        return null; // no unbind
    }, (spec) => {
        spec.addEventListener(spec.event, spec.cb);
    });

    stream.addEventType("debounce", (spec, cb) => {
        let unbind = { debounce: stream(spec.debounce) };
        let timeout = null;
        (async () => {
            for await (const e of unbind.debounce) {
                if (timeout != null) clearTimeout(timeout);
                timeout = setTimeout(() => { cb(e); }, spec.delay)
            }
        })();
        return unbind;
    }, (spec) => {
        if (timeout != null) clearTimeout(timeout);
        spec.debounce.close();
    });

    class defaults {
        constructor(def) {
            this.defaults = def;
        }
    }

    function stream(...spec) {
        let defaultspec = {};

        function bind(specs, fnh) {
            let unbindspec = [];
            function apply(spec) {
                if (spec instanceof defaults) {
                    defaultspec = spec.defaults;
                    return;
                } else if (spec == stream.done) {
                    let cb = fnh({ hint: "StreamClose" });
                    closeListeners.push(cb);
                    unbindspec.push({ [stream.done]: cb });
                    return;
                } else if (spec == stream.once || spec == stream.noSkip) {
                    return; // special events, nothing to bind to, managed by stream() directly
                } else if (typeof spec == "string") {
                    spec = events[null].bind(spec, fnh({}));
                } else if (typeof spec != "object") {
                    throw new TypeError("Invalid streamasync specification");
                } else if (Symbol.asyncIterator in spec) {
                    let cb = fnh(spec);
                    let iterator = spec[Symbol.asyncIterator]();
                    let closeNow;
                    let closed = false;
                    let closePromise = new Promise((resolve) => closeNow = resolve);
                    (async () => {
                        while (true) {
                            const event = await Promise.any([closePromise, iterator.next()]);
                            if (closed) {
                                iterator.return(null);
                                return;
                            }
                            if (event.done === true) {
                                closed = true;
                                return;
                            }
                            cb(event.value);
                        }
                    })();
                    unbindspec.push([{
                        [Symbol.asyncIterator]: () => {
                            closed = true;
                            closeNow();
                        }
                    }]);
                    return;
                }
                let cb = fnh(spec);
                mainloop: while (true) {
                    // first apply defaultspec keys neither in spec nor specific to events
                    for (let k in defaultspec) if (!(k in spec) && !(k in events)) spec[k] = defaultspec[k];
                    // find an event that consumes spc
                    for (let k in events) {
                        if (k in spec) {
                            spec = events[k].bind(spec, cb);
                            if (spec == null || (k in spec) || Array.isArray(spec)) break mainloop;
                            break;
                        }
                    }
                    // could not find an event, keep on filling defaults
                    for (let k in defaultspec) if (!(k in spec)) spec[k] = defaultspec[k];
                    for (let k in events) {
                        if (k in spec) {
                            spec = events[k].bind(spec, cb);
                            if (spec == null || (k in spec) || Array.isArray(spec)) break mainloop;
                            break;
                        }
                    }
                    // could really not find an event
                    throw new TypeError("Invalid streamasync specification: " + JSON.stringify(spec));
                }
                if (spec != null) {
                    if (Array.isArray(spec)) {
                        unbindspec.push(...spec);
                    } else {
                        unbindspec.push(spec);
                    }
                }
            }
            for (let spec of specs) {
                apply(spec);
            }
            return unbindspec;
        }

        function unbind(specs) {
            for (let spec of specs) {
                if (stream.done in spec) {
                    let idx = closeListeners.indexOf(spec[stream.done]);
                    closeListeners.splice(idx, 1);
                    continue;
                }
                if (Symbol.asyncIterator in spec) {
                    spec[Symbol.asyncIterator]();
                    continue;
                }
                for (let k in events) {
                    if (k in spec) events[k].unbind(spec);
                }
            }
        }

        let noskip = false;
        spec = spec.flat();
        if (spec.indexOf(stream.noSkip) != -1) {
            noskip = true;
        }
        let iterators = [];
        function iterator() {
            let closed = false;
            let buffer = []; // {promise,resolve:false/fn/true}
            let nextIdx = 0;
            let listenerIdx = 0;
            let emitClose = spec.indexOf(stream.done) != -1;
            let emitStart = spec.indexOf(stream.once) != -1;
            let prevEvent = null;
            function resolver(resolve, event) {
                if (event instanceof StreamCloseEvent) {
                    if (emitClose) {
                        emitClose = false;
                        resolve({ value: event });
                    } else {
                        closed = true;
                        resolve({ done: true });
                        iterator.return();
                    }
                } else {
                    resolve({ value: event });
                }
            }
            let fn = (spec) => (event) => {
                if (closed !== false) return;
                if ("hint" in spec) event.hint = spec.hint;
                if (spec.preventDefault === true) event.preventDefault();
                if (spec.stopPropagation === true) event.stopPropagation();
                if (spec.stopImmediatePropagation === true) event.stopImmediatePropagation();
                if (listenerIdx < buffer.length) {
                    // there is a promise already in place for this item
                    let entry = buffer[listenerIdx];
                    if (entry.resolve === false) {
                        // this is a special case: 
                        //   the promise has not yet had time to leak it resolve function
                        //   we handle this case by trying again later, while preserving the buffer order
                        function retry() {
                            if (entry.resolve === false) {
                                setTimeout(retry, 100);
                                return;
                            } else if (entry.resolve !== true) {
                                let eidx = buffer.indexOf(entry);
                                if (eidx < 0) return;
                                resolver(entry.resolve, event);
                                if (entry.read === true) { // was read before being set
                                    buffer.splice(eidx, 1);
                                    if (nextIdx > eidx) nextIdx--;
                                } else {
                                    listenerIdx++;
                                }

                            }
                        }
                        setTimeout(retry, 100);
                    } else if (entry.resolve === true) {
                        debugger; // should never be in this state
                    } else {
                        resolver(entry.resolve, event);
                        // was read before being set
                        buffer.splice(listenerIdx, 1);
                        if (nextIdx > listenerIdx) nextIdx--;
                    }
                } else {
                    // no promise yet for this one, create a new one, auto resolved using provided event
                    let entry = {
                        promise: new Promise((resolve) => {
                            resolver(resolve, event);
                        }),
                        resolve: true,
                        event
                    }
                    buffer.push(entry);
                    listenerIdx++;
                }
            }
            iterators.push(fn);
            let unbindspec = bind(spec, fn);
            if (!emitClose) { // makes sure we catch this event anyway
                closeListeners.push(fn({ hint: "StreamClose" }));
            }
            if (emitStart) {
                fn({ hint: "StreamOnce" })(new StreamOnceEvent());
            }
            let iterator = {
                next() {
                    //                    console.log(buffer.length+" "+(nextIdx < buffer.length));
                    if (nextIdx < buffer.length) { // there is already a promise available
                        let entry = buffer[nextIdx];
                        buffer.splice(nextIdx, 1);
                        if (listenerIdx > nextIdx) listenerIdx--;
                        if (prevEvent) {
                            entry.promise.then(() => { if (prevEvent) { prevEvent.onconsumed(); prevEvent = null; } });
                        }
                        if (entry?.event?.onconsumed) {
                            entry.promise.then(() => prevEvent = entry.event);
                        }
                        return entry.promise;
                    } else {
                        let entry = {
                            resolve: false
                        }
                        entry.promise = new Promise((resolve) => {
                            if (entry.resolve == false) entry.resolve = (event) => {
                                // entry.resolve will be called from the resolver that will already have wrapped the event correctly
                                entry.resolve = true;
                                resolve(event);
                                if (event?.value?.onconsumed) {
                                    prevEvent = event.value;
                                }
                            };
                        });
                        buffer.push(entry);
                        nextIdx++;
                        if (prevEvent) {
                            prevEvent.onconsumed();
                            prevEvent = null;
                        }
                        return entry.promise
                    }
                },
                return(v) {
                    if (closed === "all") return;
                    closed = "all";
                    unbind(unbindspec);
                    iterators.splice(iterators.indexOf(fn), 1);
                    buffer = [];
                    nextIdx = 0;
                    listenerIdx = 0;
                    return { done: true, value: v }
                }
            }
            return iterator;
        }
        let ret = {
            [Symbol.asyncIterator]: iterator,
            async next() {
                for await (const event of ret) {
                    return event;
                }
            },
            close() {
                for (let i = iterators.length - 1; i >= 0; i--) {
                    iterators[i]({ hint: "StreamClose" })(new StreamCloseEvent());
                    if (iterators[i]) {
                        iterators[i]({ hint: "StreamClose" })(new StreamCloseEvent());
                    }
                }
            },
            spec() {
                return Array.from(spec);
            }
        }
        return ret;
    }

    stream.done = Symbol();
    stream.noSkip = Symbol();
    stream.once = Symbol();

    class StreamCloseEvent extends Event {
        constructor() { super("StreamClose"); }
    }

    class StreamOnceEvent extends Event {
        constructor() { super("StreamOnce"); }
    }

    stream.StreamCloseEvent = StreamCloseEvent;
    stream.StreamOnceEvent = StreamOnceEvent;

    function bus() {
        let listeners = [];
        return {
            addListener(l) { listeners.push(l); },
            removeListener(l) {
                let idx = listeners.indexOf(l);
                if (idx != -1) listeners.splice(idx, 1);
            },
            emit(e, hint) {
                for (const l of listeners) {
                    if (hint) Object.defineProperty(e, 'hint', { writable: false, value: hint });
                    l(e);
                }
            }
        }
    }

    stream.bus = bus;

    stream.withDefaults = (def) => {
        return (...spec) => stream(new defaults(def), ...spec)
    }

    return stream;
})();

if (typeof store !== "undefined") {
    try {
        stream.addEventType("key", (spec, cb) => {
            if (!("store" in spec)) throw new TypeError("Missing store for key event");
            store.addChangeListener(spec.store, spec.key, cb);
            spec.cb = cb;
            return spec;
        }, (spec) => {
            store.removeChangeListener(spec.store, spec.key, spec.cb);
        });
    } catch (_) { } // the "key" event type was already registered
}

if (typeof module != "undefined" && module.exports) module.exports = stream;
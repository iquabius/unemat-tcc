stream = ((typeof stream == "undefined") && (typeof require == "function")) ? require("./streamasync") : stream;

class AttributeEvent extends CustomEvent {
    constructor(target, attr) {
        super("AttributeEvent", { detail: { target, attr } });
        Object.defineProperty(this, 'target', { writable: false, value: target }); // override default target prop wich is immutable
        Object.defineProperty(this, 'currentTarget', { writable: false, value: target });
        Object.defineProperty(this, 'srcElement', { writable: false, value: target });
    }
}

class IntersectionEvent extends CustomEvent {
    constructor(entry) {
        super("IntersectionEvent", { detail: entry });
        Object.defineProperty(this, 'target', { writable: false, value: entry.target }); // override default target prop wich is immutable
        Object.defineProperty(this, 'currentTarget', { writable: false, value: entry.target });
        Object.defineProperty(this, 'srcElement', { writable: false, value: entry.target });
    }
}

class ResizeEvent extends CustomEvent {
    constructor(entry) {
        super("ResizeEvent", { detail: entry });
        Object.defineProperty(this, 'target', { writable: false, value: entry.target }); // override default target prop wich is immutable
        Object.defineProperty(this, 'currentTarget', { writable: false, value: entry.target });
        Object.defineProperty(this, 'srcElement', { writable: false, value: entry.target });
    }
}

class ChildListEvent extends CustomEvent {
    constructor(entry) {
        super("ChildListEvent", { detail: entry });
        Object.defineProperty(this, 'target', { writable: false, value: entry.target }); // override default target prop wich is immutable
        Object.defineProperty(this, 'currentTarget', { writable: false, value: entry.target });
        Object.defineProperty(this, 'srcElement', { writable: false, value: entry.target });
    }
}

class PerformanceEvent extends CustomEvent {
    constructor(entry) {
        super("PerformanceEvent", { detail: entry });
    }
}

class ResponseEvent extends CustomEvent {
    constructor(entry) {
        super("ResponseEvent", { detail: entry });
    }
}

class AnimationEvent extends Event {
    #cb;
    constructor(cb) {
        super("AnimationEvent");
        this.#cb = cb;
    }
    onconsumed() {
        this.#cb();
    }
}

class IdleEvent extends Event {
    #cb;
    constructor(cb) {
        super("IdleEvent");
        this.#cb = cb;
    }
    onconsumed() {
        this.#cb();
    }
}

stream.addEventType(null, (spec) => { // special null key to catch strings
    // rewrites the string spec to dom spec
    let specs = spec.split('|');
    if (specs.length < 2) throw new TypeError("Invalid stream event " + spec);
    spec = { preventDefault: true };
    if (specs.length > 1) spec.hint = specs[2];
    if (specs[0].startsWith('!')) {
        spec.dom = root.querySelectorAll(specs[0].substring(1));
    } else {
        spec.dom = specs[0];
    }
    if (specs[1].startsWith('[') && specs[2].endsWith(']')) {
        spec.attr = specs[1].substring(1, specs[1].length - 1);
    } else {
        spec.event = specs[1];
    }
    return spec;
});

stream.addEventType('dom', (spec, cb) => {
    if ("event" in spec) {
        if (spec.event == "resize") {
            let observer = new ResizeObserver((entries) => {
                for (const entry of entries) {
                    cb(new ResizeEvent(entry))
                }
            });
            if (typeof spec.dom == "string") {
                throw new Error("StreamAsync resize event does not support CSS Selectors");
            } else if ((spec.dom instanceof NodeList) || Array.isArray(spec.dom)) {
                for (const el of spec.dom) observer.observe(el);
            } else {
                observer.observe(spec.dom);
            }
            return { dom: spec.dom, observer };
        } else if (spec.event == "children") {
            let observer = new MutationObserver((entries) => {
                for (const entry of entries) {
                    cb(new ChildListEvent(entry))
                }
            });
            if (typeof spec.dom == "string") {
                throw new Error("StreamAsync children event does not support CSS Selectors");
            } else if ((spec.dom instanceof NodeList) || Array.isArray(spec.dom)) {
                for (const el of spec.dom) observer.observe(el, { childList: true });
            } else {
                observer.observe(spec.dom, { childList: true });
            }
            return { dom: spec.dom, observer };
        } else if (spec.event == "descendants") {
            let observer = new MutationObserver((entries) => {
                for (const entry of entries) {
                    cb(new ChildListEvent(entry))
                }
            });
            if (typeof spec.dom == "string") {
                throw new Error("StreamAsync descendants event does not support CSS Selectors");
            } else if ((spec.dom instanceof NodeList) || Array.isArray(spec.dom)) {
                for (const el of spec.dom) observer.observe(el, { childList: true, subtree: true });
            } else {
                observer.observe(spec.dom, { childList: true, subtree: true });
            }
        } else if (spec.event == "descendantsAndAttributes") {
            let observer = new MutationObserver((entries) => {
                for (const entry of entries) {
                    cb(new ChildListEvent(entry))
                }
            });
            if (typeof spec.dom == "string") {
                throw new Error("StreamAsync descendantsAndAttributes event does not support CSS Selectors");
            } else if ((spec.dom instanceof NodeList) || Array.isArray(spec.dom)) {
                for (const el of spec.dom) observer.observe(el, { childList: true, subtree: true, attributes: true });
            } else {
                observer.observe(spec.dom, { childList: true, subtree: true, attributes: true });
            }
        } else {
            if (typeof spec.dom == "string") {
                // string => CSS selector, bound on root, applied on selector match
                // convenient to bind for events on children that may change over time
                let wrapped = (event) => {
                    if (event.target.matches(spec.dom)) cb(event);
                }
                let o = ("root" in spec) ? spec.root : document.body;
                o.addEventListener(spec.event, wrapped);
                return { dom: o, event: spec.event, cb: wrapped };
            } else if ((spec.dom instanceof NodeList) || Array.isArray(spec.dom)) {
                let unbind = [];
                for (const el of spec.dom) {
                    el.addEventListener(spec.event, cb);
                    unbind.push({ dom: el, event: spec.event, cb });
                }
                return unbind;
            } else if (spec.dom instanceof Element) {
                spec.dom.addEventListener(spec.event, cb);
                return { dom: spec.dom, event: spec.event, cb };
            } else {
                throw new TypeError("Invalid dom element " + spec);
            }
        }
    }
    if ("attr" in spec) {
        let observer = new MutationObserver((mutations) => {
            let attrs = new Set(spec.attr.split(","));
            for (const mutation of mutations) {
                if (mutation.type == "attributes" && (attrs.has('*') || attrs.has(mutation.attributeName))) {
                    cb(new AttributeEvent(mutation.target, mutation.attributeName));
                }
            }
        });
        if (typeof spec.dom == "string") {
            // string => CSS selector, bound on root, applied on selector match
            // convenient to bind for events on children that may change over time
            // attribute change listener
            let attrs = new Set(spec.attr.split(","));
            let observer = new MutationObserver((mutations) => {
                for (const mutation of mutations) {
                    if (mutation.type == "attributes" && attrs.has(mutation.attributeName) && mutation.target.matches(spec.dom)) {
                        cb(new AttributeEvent(mutation.target, mutation.attributeName));
                    }
                }
            });
            let o = ("root" in spec) ? spec.root : document.body;
            observer.observe(o, { attributes: true, subtree: true });
        } else if ((spec.dom instanceof NodeList) || Array.isArray(spec.dom)) {
            for (const el of spec.dom) observer.observe(el, { attributes: true });
        } else {
            observer.observe(spec.dom, { attributes: true })
        }
        return { dom: spec.com, observer };
    }
    if ("intersection" in spec) {
        let observer = new IntersectionObserver((entries) => {
            for (const entry of entries) {
                cb(new IntersectionEvent(entry))
            }
        }, spec.intersection);
        if (typeof spec.dom == "string") {
            throw new Error("StreamAsync intersection does not support CSS Selectors");
        } else if (spec.dom instanceof NodeList) {
            for (const el of spec.dom) observer.observe(el);
        } else {
            observer.observe(spec.dom);
        }
    }
}, (spec) => {
    if ("event" in spec) return spec.dom.removeEventListener(spec.evnt, spec.cb);
    if ("observer" in spec) return spec.observer.disconnect();
});

stream.addEventType("performance", (spec, cb) => {
    let observer = new PerformanceObserver((list) => {
        for (const entry of list.getEntries()) {
            cb(new PerformanceEvent(entry))
        }
    });
    observer.observe({ entryTypes: spec.performance });
    return { performance: spec.performance, observer };
}, (spec) => {
    spec.observe.disconnect();
});

stream.addEventType("animationFrame", (spec, cb) => {
    let unbind = { animationFrame: false };
    function run() {
        window.requestAnimationFrame(() => {
            if (unbind.animationFrame) return;
            cb(new AnimationEvent(() => {
                run();
            }));
        })
    }
    run();
    return unbind;
}, (spec) => {
    spec.animationFrame = true;
});

stream.addEventType("idle", (spec, cb) => {
    let unbind = { idle: false };
    function run() {
        window.requestIdleCallback(() => {
            if (unbind.animationFrame) return;
            cb(new IdleEvent(() => {
                run();
            }));
        })
    }
    run();
    return unbind;
}, (spec) => {
    spec.idle = true;
});

stream.addEventType("ajax", (spec, cb) => {
    if (!(spec.ajax instanceof StreamRequest)) {
        throw new TypeError("ajax requires a StreamRequest object created by stream.ajax()");
    }
    spec.ajax.addReceiver(cb);
    return { ajax: spec.ajax, cb }
}, (spec) => {
    spec.ajax.removeReceiver(spec.cb);
});

class StreamRequest extends Request {
    #receivers = [];
    #pending = null;
    #autoBody = null;  // function automatically applied for sending
    #autoResponse = null; // function automatically applied for receiving
    constructor(...params) {
        super(...params);
        this.#pending = new AbortController();
        let opt = params[1];
        if (opt) {
            if ("autoBody" in opt) {
                this.#autoBody = opt.autoBody;
            } else if (("headers" in opt) && (typeof opt.headers == "object") && opt.headers["Content-type"] == "application/x-www-form-urlencoded") {
                this.#autoBody = (body) => new URLSearchParams(body);
            } else if (("headers" in opt) && (typeof opt.headers == "object") && opt.headers["Content-type"] == "application/json") {
                this.#autoBody = (body) => JSON.stringify(body);
            } else if (opt.method == "POST" && (!opt.headers || !opt.headers["Content-Type"])) {
                if (!opt.headers) opt.headers = {};
                opt.headers["Content-type"] == "application/x-www-form-urlencoded";
                this.#autoBody = (body) => new URLSearchParams(body);
            }
            if ("autoResponse" in opt) {
                this.#autoResponse = opt.autoResponse;
            }
        }
    }
    addReceiver(r) {
        this.#receivers.push(r);
    }
    removeReceiver(r) {
        let idx = this.#receivers.indexOf(r);
        if (idx >= 0) this.#receivers.splice(idx, 1);
        if (this.#receivers.length == 0) {
            this.#pending.abort();
        }
    }
    emit(override) {
        let url;
        if ("url" in override) {
            url = new URL(override.url, this.url);
        } else {
            url = new URL(this.url);
        }
        // recreate on option object that can be manipulated to emit the actual request
        let opt = {
            method: this.method,
            headers: (() => {
                let out = {};
                for (const k of this.headers.entries()) out[k[0]] = k[1];
                return out;
            })(),
            destination: this.destination,
            referrer: this.referrer,
            mode: this.mode,
            credentials: this.credentials,
            cache: this.cache,
            redirect: this.redirect,
            signal: this.#pending.signal
        }
        if (this.bodyUsed) {
            opt.body = this.body;
        }
        if (typeof override == "object" && ("body" in override) && (override.body.constructor == Object) && opt.method.toLocaleUpperCase().trim() == "GET") {
            // get method, json body => automatic URL encoding
            let params = new URLSearchParams(override.body.constructor);
            if (url.search.length > 0) {
                url.search += "&" + params.toString();
            } else {
                url.search += "?" + params.toString();
            }
        }
        if (typeof override == "object" && ("body" in override) && this.#autoBody != null) {
            opt.body = this.#autoBody(override.body);
        }
        for (let k in override) {
            if (k != "body") opt[k] = override[k];
        }

        let actualrequest = new Request(url.href, opt);
        const receive = (detail) => {
            let event = new ResponseEvent(detail);
            for (let receiver of this.#receivers) {
                receiver(event);
            }
        }
        fetch(actualrequest).then((response) => { // emit is not async, cannot use await
            if (!response.ok) {
                receive({ error: response.statusText, response, status: response.status, request: override });
            } else if (typeof this.#autoResponse == "string") {
                response[this.#autoResponse]().then((result) => {
                    receive({ success: result, request: override });
                }).catch((err) => {
                    receive({ error: err.message, thrown: err, request: override });
                });
            } else if (typeof this.#autoResponse == "function") {
                let response;
                try {
                    response = this.#autoResponse(response);
                } catch (err) {
                    receive({ error: err.message, thrown: err, request: override });
                    return;
                }
                if (response instanceof Promise) {
                    response.then((result) => {
                        receive({ success: result, request: override });
                    }).catch((err) => {
                        receive({ error: err.message, thrown: err, request: override });
                    })
                } else {
                    receive({ success: response, request: override });
                }
            } else {
                receive({ success: response, request: override });
            }
        }).catch((err) => {
            receive({ error: err.message, thrown: err, request: override });
        });
    }
}

stream.request = (...args) => new StreamRequest(...args);

if (typeof module !== "undefined" && ("exports" in module)) module.exports = {
    AttributeEvent, ChildListEvent, IntersectionEvent, PerformanceEvent,
    ResizeEvent, ResponseEvent
};
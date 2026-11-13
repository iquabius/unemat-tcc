// Meyerovich et al. (2009, p. 2, Fig. 1), copiado como está no artigo,
// com o timerID/timerId do original e o HTML depois do script.

// #region listagem
var timerID = null;
var elapsedTime = 0;
function doEverySecond() {
  elapsedTime += 1;
  document.getElementById("curTime")
    .innerHTML = elapsedTime; }
function startTimer() {
  timerId = setInterval("doEverySecond()", 1000); }
function resetElapsed() {
  elapsedTime = 0; }

<body onload="startTimer()">
<input id="reset" type="button" value="Reset"
  onclick="resetElapsed()"/>
<div id="curTime"> </div>
</body>
// #endregion listagem

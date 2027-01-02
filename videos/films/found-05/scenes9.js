/* not drawn yet: steps 10 to 27 are empty, so that the engine can build the film. Take a step out of this list when it is drawn. */
(function () {
  var S = KIT.S; [10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25, 26, 27].forEach(function (n) { if (!S[n]) S[n] = function () { return { s: '', dy: 0 }; }; }); // not drawn yet
})();

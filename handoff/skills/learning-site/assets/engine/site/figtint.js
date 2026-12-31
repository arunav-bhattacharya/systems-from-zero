/* Mark each text of a format 2 figure that sits on a tinted object.
   In the Origin dark theme an object keeps its light tint, so a text on it must stay dark ink, and a
   text on the sheet turns light. The figure kit (brief/gen/fig2.py) writes rects and texts in drawing
   order with plain numbers, so the last rect under a text says where the text sits.
   figTint(svg) takes the SVG text of one drawing and gives it back with "on-tint" added to those texts.
   The page script and site/figshot.cjs both use it. */
(function (g) {
  var HUE = /\b(sky|mint|peach|lilac|butter|stone|acc)\b/;
  var TAG = /<(rect|text)\b([^>]*)>/g;
  function num(a, k) { var m = new RegExp("\\b" + k + '="(-?[\\d.]+)"').exec(a); return m ? +m[1] : NaN; }
  g.figTint = function (svg) {
    var rects = [];
    return String(svg).replace(TAG, function (all, tag, a) {
      var cls = (/\bclass="([^"]*)"/.exec(a) || [0, ""])[1];
      if (tag === "rect") { rects.push({ x: num(a, "x"), y: num(a, "y"), w: num(a, "width"), h: num(a, "height"), hue: HUE.test(cls) && !/\bghost\b/.test(cls) }); return all; }
      if (/\bon-(acc|tint)\b/.test(cls)) return all;
      var anchor = (/text-anchor="(\w+)"/.exec(a) || [0, "start"])[1];
      var x = num(a, "x") + (anchor === "start" ? 6 : anchor === "end" ? -6 : 0), y = num(a, "y") - 4, on = false;
      for (var i = 0; i < rects.length; i++) { var r = rects[i]; if (x > r.x && x < r.x + r.w && y > r.y && y < r.y + r.h) on = r.hue; }
      return on ? all.replace('class="' + cls + '"', 'class="' + cls + ' on-tint"') : all;
    });
  };
})(typeof module !== "undefined" && module.exports ? module.exports : window);

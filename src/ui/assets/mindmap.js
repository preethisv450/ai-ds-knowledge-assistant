/* A mind map: one central idea, branches left and right, elbow connectors.
 *
 * Layout is a tidy tree over measured node boxes, so nothing overlaps whatever
 * the labels say. Kept free of DOM queries so it can be unit tested under node;
 * rendering lives below it and the page glue at the end.
 */
(function (global) {
  "use strict";

  // ---------------------------------------------------------------- palettes
  // Twelve hues, so a programme with twelve subjects gets twelve distinct
  // branch colours rather than wrapping round and repeating.
  var PALETTES = {
    "Soft":     ["#4C6FBF", "#7C5CC4", "#1F9E8E", "#4F9A3F", "#D98324",
                 "#D5635B", "#C4588E", "#B59413", "#3E8FA8", "#8A6BD1",
                 "#2F8F5B", "#C06C3E"],
    "Ocean":    ["#2A6FAF", "#3E8FA8", "#4AA3A2", "#5C8FC7", "#6E73B8",
                 "#3C9D85", "#2F7F9E", "#5F6FA8", "#47A0BC", "#7A86C9",
                 "#2E8C77", "#4C7FB2"],
    "Earth":    ["#A2653E", "#7E8B3C", "#57795C", "#9A7B3F", "#8A5B52",
                 "#6B7A8F", "#A3784F", "#5F6B4A", "#8E6A6A", "#70804F",
                 "#9A8445", "#6E6356"],
    "Contrast": ["#1F3F8F", "#8A2D7A", "#0F7A6A", "#2F7A1F", "#B35C00",
                 "#A62E2E", "#7A2E8A", "#6A5A00", "#15607F", "#5B2E9E",
                 "#0E7340", "#8F3F10"]
  };
  var CENTRE_COLOR = "#0F2A62";

  function hexToRgb(hex) {
    var h = hex.replace("#", "");
    return [parseInt(h.slice(0, 2), 16), parseInt(h.slice(2, 4), 16), parseInt(h.slice(4, 6), 16)];
  }
  function rgbToHex(c) {
    return "#" + c.map(function (v) {
      var s = Math.max(0, Math.min(255, Math.round(v))).toString(16);
      return s.length < 2 ? "0" + s : s;
    }).join("");
  }
  /** Mix a colour towards white. amount 0 = unchanged, 1 = white. */
  function tint(hex, amount) {
    var c = hexToRgb(hex);
    return rgbToHex(c.map(function (v) { return v + (255 - v) * amount; }));
  }
  function readableOn(hex) {
    var c = hexToRgb(hex);
    var lum = (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) / 255;
    return lum > 0.62 ? "#15203A" : "#FFFFFF";
  }

  // Depth 1 keeps the branch colour; deeper levels get progressively softer
  // shades of the same hue so a branch reads as one family.
  function shadeFor(branchColor, depth) {
    if (depth <= 1) return branchColor;
    var steps = [0, 0, 0.42, 0.62, 0.76, 0.84];
    return tint(branchColor, steps[Math.min(depth, steps.length - 1)]);
  }

  // ------------------------------------------------------------- text sizing
  var FONT_STACK = "Inter, 'Segoe UI', system-ui, sans-serif";

  function styleFor(depth) {
    if (depth === 0) return { size: 17, weight: 700, maxWidth: 230, padX: 20, padY: 14 };
    if (depth === 1) return { size: 15, weight: 650, maxWidth: 205, padX: 16, padY: 11 };
    if (depth === 2) return { size: 14, weight: 500, maxWidth: 190, padX: 14, padY: 10 };
    return { size: 13, weight: 500, maxWidth: 180, padX: 13, padY: 9 };
  }

  /** Measure with a canvas when there is one; fall back to a width estimate. */
  function makeMeasurer() {
    var ctx = null;
    if (typeof document !== "undefined" && document.createElement) {
      try { ctx = document.createElement("canvas").getContext("2d"); } catch (e) { ctx = null; }
    }
    return function (text, size, weight) {
      if (ctx) {
        ctx.font = weight + " " + size + "px " + FONT_STACK;
        return ctx.measureText(text).width;
      }
      return text.length * size * 0.54;   // only used in tests
    };
  }

  /** Break a label into lines that each fit maxWidth. Never truncates. */
  function wrap(text, measure, style) {
    var words = String(text).split(/\s+/).filter(Boolean);
    var lines = [], line = "";
    for (var i = 0; i < words.length; i++) {
      var word = words[i];
      var trial = line ? line + " " + word : word;
      if (line && measure(trial, style.size, style.weight) > style.maxWidth) {
        lines.push(line);
        line = word;
      } else {
        line = trial;
      }
    }
    if (line) lines.push(line);
    return lines.length ? lines : [""];
  }

  function sizeNode(node, measure) {
    var style = styleFor(node.depth);
    node.style = style;
    node.lines = wrap(node.label, measure, style);
    var widest = 0;
    for (var i = 0; i < node.lines.length; i++) {
      widest = Math.max(widest, measure(node.lines[i], style.size, style.weight));
    }
    node.lineHeight = Math.round(style.size * 1.32);
    // A node is exactly as wide and tall as its text needs. Nothing is clipped;
    // the layout works around whatever comes out of here.
    node.w = Math.ceil(widest) + style.padX * 2;
    node.h = node.lines.length * node.lineHeight + style.padY * 2;
    return node;
  }

  // ------------------------------------------------------------------ layout
  var GAP_X = 72;      // horizontal gap between a parent and its children
  var GAP_Y = 18;      // vertical gap between siblings
  var GROUP_GAP = 10;  // extra breathing room between whole sub-branches

  function visibleChildren(node) {
    return node.collapsed ? [] : (node.children || []);
  }

  /** Height a subtree needs, stored on the node for the placement pass. */
  function measureSubtree(node) {
    var kids = visibleChildren(node);
    if (!kids.length) {
      node.extent = node.h;
      return node.extent;
    }
    var total = 0;
    for (var i = 0; i < kids.length; i++) {
      total += measureSubtree(kids[i]);
      if (i) total += GAP_Y + (kids[i].children && kids[i].children.length ? GROUP_GAP : 0);
    }
    node.extent = Math.max(node.h, total);
    return node.extent;
  }

  /** Place a subtree whose vertical band starts at `top`, growing to the side. */
  function place(node, left, top, dir) {
    node.y = top + node.extent / 2;
    node.x = dir > 0 ? left : left - node.w;
    var kids = visibleChildren(node);
    if (!kids.length) return;
    var childLeft = dir > 0 ? node.x + node.w + GAP_X : node.x - GAP_X;
    var span = 0;
    for (var i = 0; i < kids.length; i++) {
      span += kids[i].extent;
      if (i) span += GAP_Y + (kids[i].children && kids[i].children.length ? GROUP_GAP : 0);
    }
    var cursor = node.y - span / 2;
    for (var j = 0; j < kids.length; j++) {
      place(kids[j], childLeft, cursor, dir);
      cursor += kids[j].extent + GAP_Y +
                (kids[j].children && kids[j].children.length ? GROUP_GAP : 0);
    }
  }

  /**
   * Full layout. Splits the root's branches between left and right, putting the
   * next branch on whichever side is currently shorter, so one heavy branch
   * cannot make the map lopsided.
   */
  function layout(root, measure) {
    forEach(root, function (n) { sizeNode(n, measure); });

    var branches = visibleChildren(root);
    branches.forEach(measureSubtree);

    var rightSide = [], leftSide = [], rightH = 0, leftH = 0;
    var ordered = branches.slice().sort(function (a, b) { return b.extent - a.extent; });
    ordered.forEach(function (b) {
      if (rightH <= leftH) { rightSide.push(b); rightH += b.extent + GAP_Y; }
      else { leftSide.push(b); leftH += b.extent + GAP_Y; }
    });
    // Keep the original order within each side so the reading order is stable.
    var rank = {};
    branches.forEach(function (b, i) { rank[b.id] = i; });
    var byRank = function (a, b) { return rank[a.id] - rank[b.id]; };
    rightSide.sort(byRank);
    leftSide.sort(byRank);

    function sideHeight(list) {
      var h = 0;
      list.forEach(function (b, i) { h += b.extent + (i ? GAP_Y + GROUP_GAP : 0); });
      return h;
    }
    var rh = sideHeight(rightSide), lh = sideHeight(leftSide);

    root.x = -root.w / 2;
    root.y = 0;

    function run(list, dir, total) {
      var cursor = -total / 2;
      list.forEach(function (b, i) {
        if (i) cursor += GAP_Y + GROUP_GAP;
        place(b, dir > 0 ? root.x + root.w + GAP_X : root.x - GAP_X, cursor, dir);
        b.side = dir;
        forEach(b, function (n) { n.side = dir; });
        cursor += b.extent;
      });
    }
    run(rightSide, 1, rh);
    run(leftSide, -1, lh);

    return { root: root, left: leftSide, right: rightSide };
  }

  // ------------------------------------------------------------------ walkers
  function forEach(node, fn, depth) {
    fn(node, depth || 0);
    (node.children || []).forEach(function (c) { forEach(c, fn, (depth || 0) + 1); });
  }
  function forEachVisible(node, fn) {
    fn(node);
    visibleChildren(node).forEach(function (c) { forEachVisible(c, fn); });
  }

  function bounds(root) {
    var x1 = Infinity, y1 = Infinity, x2 = -Infinity, y2 = -Infinity;
    forEachVisible(root, function (n) {
      x1 = Math.min(x1, n.x); y1 = Math.min(y1, n.y - n.h / 2);
      x2 = Math.max(x2, n.x + n.w); y2 = Math.max(y2, n.y + n.h / 2);
    });
    return { x1: x1, y1: y1, x2: x2, y2: y2, w: x2 - x1, h: y2 - y1 };
  }

  /** Prepare the tree: depth, parent links, branch colour, collapsed flag. */
  function decorate(root, palette) {
    var colors = PALETTES[palette] || PALETTES.Soft;
    root.depth = 0;
    root.parent = null;
    root.branch = CENTRE_COLOR;
    (root.children || []).forEach(function (child, i) {
      var colour = colors[i % colors.length];
      forEach(child, function (n, d) { n.branch = colour; });
    });
    forEach(root, function (n, d) {
      n.depth = d;
      n.fill = d === 0 ? CENTRE_COLOR : shadeFor(n.branch, d);
      n.text = readableOn(n.fill);
      (n.children || []).forEach(function (c) { c.parent = n; });
    });
    return root;
  }

  /** The elbow from a parent's edge to a child's edge: across, down, across. */
  function elbow(parent, child) {
    var dir = child.x > parent.x ? 1 : -1;
    var px = dir > 0 ? parent.x + parent.w : parent.x;
    var cx = dir > 0 ? child.x : child.x + child.w;
    var mid = px + dir * (GAP_X / 2);
    if (Math.abs(parent.y - child.y) < 0.5) {
      return "M" + px + "," + parent.y + " L" + cx + "," + child.y;
    }
    return "M" + px + "," + parent.y +
           " L" + mid + "," + parent.y +
           " L" + mid + "," + child.y +
           " L" + cx + "," + child.y;
  }

  global.MindMap = {
    PALETTES: PALETTES,
    layout: layout,
    decorate: decorate,
    bounds: bounds,
    elbow: elbow,
    forEach: forEach,
    forEachVisible: forEachVisible,
    makeMeasurer: makeMeasurer,
    wrap: wrap,
    tint: tint,
    readableOn: readableOn,
    GAP_X: GAP_X
  };
})(typeof module !== "undefined" && module.exports ? module.exports : window);

/* ------------------------------------------------------------------ the view
 * Rendering and interaction. Separate from the layout above so the layout can
 * be tested on its own and swapped without touching any of this.
 */
(function (global) {
  "use strict";
  if (typeof document === "undefined") return;      // under node: layout only
  var MM = global.MindMap;
  if (!MM) return;
  var SVGNS = "http://www.w3.org/2000/svg";

  function el(name, attrs) {
    var node = document.createElementNS(SVGNS, name);
    for (var k in attrs) if (attrs.hasOwnProperty(k)) node.setAttribute(k, attrs[k]);
    return node;
  }

  function View(opts) {
    this.host = opts.host;
    this.tree = opts.tree;
    this.palette = opts.palette || "Soft";
    this.onSelect = opts.onSelect || function () {};
    this.measure = MM.makeMeasurer();
    this.scale = 1;
    this.tx = 0;
    this.ty = 0;
    this.selected = null;
    this.avoid = opts.avoid || null;   // a rect the card occupies, to pan around
    this.openTo(opts.openTo);
    this.build();
  }

  /**
   * How much of the map is open on arrival. A whole programme is 400+ boxes;
   * shown at once they shrink to illegible specks, so deep levels start closed
   * and the student opens the branch they want. Nothing is hidden permanently.
   */
  View.prototype.openTo = function (depth) {
    var total = 0;
    MM.forEach(this.tree, function () { total += 1; });
    var limit = depth;
    if (limit === undefined || limit === null) {
      limit = total > 150 ? 1 : (total > 40 ? 2 : 99);
    }
    MM.forEach(this.tree, function (n, d) {
      if ((n.children || []).length) n.collapsed = d >= limit;
    });
  };

  View.prototype.build = function () {
    this.svg = el("svg", { class: "mm-svg", width: "100%", height: "100%" });
    this.viewport = el("g", {});
    this.edgeLayer = el("g", { class: "mm-edges" });
    this.nodeLayer = el("g", { class: "mm-nodes" });
    this.viewport.appendChild(this.edgeLayer);
    this.viewport.appendChild(this.nodeLayer);
    this.svg.appendChild(this.viewport);
    this.host.appendChild(this.svg);
    this.wirePanZoom();
    this.draw(true);
  };

  View.prototype.draw = function (refit) {
    MM.decorate(this.tree, this.palette);
    MM.layout(this.tree, this.measure);

    while (this.edgeLayer.firstChild) this.edgeLayer.removeChild(this.edgeLayer.firstChild);
    while (this.nodeLayer.firstChild) this.nodeLayer.removeChild(this.nodeLayer.firstChild);

    var self = this;
    var path = this.pathToRoot(this.selected);

    MM.forEachVisible(this.tree, function (node) {
      (node.collapsed ? [] : (node.children || [])).forEach(function (child) {
        var lit = path.indexOf(child.id) >= 0 && path.indexOf(node.id) >= 0;
        var line = el("path", {
          d: MM.elbow(node, child),
          fill: "none",
          stroke: child.depth <= 1 ? child.branch : MM.tint(child.branch, 0.3),
          "stroke-width": child.depth <= 1 ? 2 : 1.4,
          "stroke-linejoin": "round",
          class: "mm-edge" + (lit ? " is-lit" : "") +
                 (self.selected && !lit ? " is-dim" : "")
        });
        self.edgeLayer.appendChild(line);
      });
    });

    MM.forEachVisible(this.tree, function (node) {
      self.nodeLayer.appendChild(self.nodeEl(node, path));
    });

    if (refit) this.fit();
    else this.apply();
  };

  View.prototype.pathToRoot = function (id) {
    if (!id) return [];
    var found = null;
    MM.forEach(this.tree, function (n) { if (n.id === id) found = n; });
    var out = [];
    while (found) { out.push(found.id); found = found.parent; }
    return out;
  };

  View.prototype.nodeEl = function (node, path) {
    var self = this;
    var lit = path.indexOf(node.id) >= 0;
    var group = el("g", {
      class: "mm-node" + (node.id === this.selected ? " is-selected" : "") +
             (this.selected && !lit ? " is-dim" : ""),
      transform: "translate(" + node.x + "," + (node.y - node.h / 2) + ")"
    });
    var radius = node.depth === 0 ? node.h / 2 : (node.depth === 1 ? 12 : 9);
    group.appendChild(el("rect", {
      x: 0, y: 0, width: node.w, height: node.h, rx: radius, ry: radius,
      fill: node.fill,
      stroke: node.depth >= 2 ? MM.tint(node.branch, 0.12) : "none",
      "stroke-width": node.depth >= 2 ? 1 : 0,
      class: "mm-box"
    }));

    var text = el("text", {
      x: node.w / 2, fill: node.text,
      "font-family": "Inter, 'Segoe UI', system-ui, sans-serif",
      "font-size": node.style.size,
      "font-weight": node.style.weight,
      "text-anchor": "middle"
    });
    var first = node.style.padY + node.lineHeight * 0.76;
    node.lines.forEach(function (line, i) {
      var span = el("tspan", { x: node.w / 2, y: first + i * node.lineHeight });
      span.textContent = line;
      text.appendChild(span);
    });
    group.appendChild(text);

    // No toggle on the centre: collapsing it would blank the map, and the
    // Collapse button in the toolbar already does that deliberately.
    if (node.depth > 0 && (node.children || []).length) {
      var dir = node.side || 1;
      var cx = dir > 0 ? node.w + 11 : -11;
      var toggle = el("g", { class: "mm-toggle" });
      toggle.appendChild(el("circle", {
        cx: cx, cy: node.h / 2, r: 9,
        fill: "#FFFFFF", stroke: node.branch, "stroke-width": 1.6
      }));
      var sign = el("text", {
        x: cx, y: node.h / 2 + 4, "text-anchor": "middle",
        "font-family": "Inter, 'Segoe UI', sans-serif", "font-size": 13,
        "font-weight": 700, fill: node.branch
      });
      sign.textContent = node.collapsed ? "+" : "−";
      toggle.appendChild(sign);
      toggle.addEventListener("click", function (ev) {
        ev.stopPropagation();
        node.collapsed = !node.collapsed;
        self.draw(false);
      });
      group.appendChild(toggle);
    }

    group.addEventListener("click", function (ev) {
      ev.stopPropagation();
      self.select(node.id);
    });
    return group;
  };

  View.prototype.select = function (id) {
    this.selected = id;
    this.draw(false);
    var found = null;
    MM.forEach(this.tree, function (n) { if (n.id === id) found = n; });
    this.onSelect(found);
    if (found) this.revealNode(found);
  };

  /** Slide the view just enough that the card does not sit over the node. */
  View.prototype.revealNode = function (node) {
    if (!this.avoid) return;
    var box = this.size();
    var card = this.avoid();
    if (!card) return;
    var x = this.tx + node.x * this.scale;
    var y = this.ty + node.y * this.scale;
    var w = node.w * this.scale, h = node.h * this.scale;
    var hidden = x < card.right && x + w > card.left &&
                 y + h / 2 > card.top && y - h / 2 < card.bottom;
    if (!hidden) return;
    var lift = (y + h / 2) - card.top + 24;
    var room = this.ty - lift;
    this.ty -= lift;
    if (y - lift - h / 2 < 10) this.ty = room + lift - (y - h / 2) + 14;
    this.apply();
  };

  View.prototype.clearSelection = function () {
    if (!this.selected) return;
    this.selected = null;
    this.draw(false);
    this.onSelect(null);
  };

  View.prototype.apply = function () {
    this.viewport.setAttribute("transform",
      "translate(" + this.tx + "," + this.ty + ") scale(" + this.scale + ")");
  };

  View.prototype.size = function () {
    var r = this.host.getBoundingClientRect();
    return { w: r.width || 900, h: r.height || 560 };
  };

  View.prototype.fit = function () {
    var b = MM.bounds(this.tree), box = this.size(), pad = 34;
    var scale = Math.min((box.w - pad * 2) / Math.max(b.w, 1),
                         (box.h - pad * 2) / Math.max(b.h, 1));
    // Never blow a small map up past life size, and never shrink text into
    // illegibility just to make everything fit at once -- pan instead.
    this.scale = Math.max(0.38, Math.min(scale, 1.15));
    this.tx = box.w / 2 - (b.x1 + b.w / 2) * this.scale;
    this.ty = box.h / 2 - (b.y1 + b.h / 2) * this.scale;
    this.apply();
  };

  View.prototype.zoomBy = function (factor, originX, originY) {
    var box = this.size();
    var ox = originX === undefined ? box.w / 2 : originX;
    var oy = originY === undefined ? box.h / 2 : originY;
    var next = Math.max(0.2, Math.min(2.6, this.scale * factor));
    this.tx = ox - (ox - this.tx) * (next / this.scale);
    this.ty = oy - (oy - this.ty) * (next / this.scale);
    this.scale = next;
    this.apply();
  };

  View.prototype.setPalette = function (name) {
    this.palette = name;
    this.draw(false);
  };

  View.prototype.setCollapsed = function (collapsed) {
    MM.forEach(this.tree, function (n) {
      if (n.depth > 0 && (n.children || []).length) n.collapsed = collapsed;
    });
    this.draw(true);
  };

  View.prototype.reset = function () {
    this.selected = null;
    this.openTo(undefined);
    this.draw(true);
    this.onSelect(null);
  };

  View.prototype.wirePanZoom = function () {
    var self = this, dragging = false, lastX = 0, lastY = 0, moved = 0, downOn = null;

    // No setPointerCapture here. Capturing on the <svg> retargets the pointer
    // events, so the click never reaches the node's own <g> and the card never
    // opens. Tracking the drag on window instead keeps both working.
    this.svg.addEventListener("pointerdown", function (ev) {
      dragging = true; moved = 0; downOn = ev.target;
      lastX = ev.clientX; lastY = ev.clientY;
      self.svg.classList.add("is-dragging");
    });
    function move(ev) {
      if (!dragging) return;
      var dx = ev.clientX - lastX, dy = ev.clientY - lastY;
      moved += Math.abs(dx) + Math.abs(dy);
      lastX = ev.clientX; lastY = ev.clientY;
      self.tx += dx; self.ty += dy;
      self.apply();
    }
    function stop(ev) {
      if (!dragging) return;
      dragging = false;
      self.svg.classList.remove("is-dragging");
      // A press that did not move, on nothing in particular, clears the card.
      var onNode = downOn && downOn.closest && downOn.closest(".mm-node");
      if (moved < 4 && !onNode) self.clearSelection();
      downOn = null;
    }
    window.addEventListener("pointermove", move);
    window.addEventListener("pointerup", stop);
    window.addEventListener("pointercancel", stop);

    this.svg.addEventListener("wheel", function (ev) {
      ev.preventDefault();
      var rect = self.svg.getBoundingClientRect();
      // A trackpad fires many small deltas; damp them or the map leaps.
      var factor = Math.exp(-ev.deltaY * 0.0016);
      self.zoomBy(factor, ev.clientX - rect.left, ev.clientY - rect.top);
    }, { passive: false });

    window.addEventListener("keydown", function (ev) {
      var step = 60;
      if (ev.key === "ArrowLeft") self.tx += step;
      else if (ev.key === "ArrowRight") self.tx -= step;
      else if (ev.key === "ArrowUp") self.ty += step;
      else if (ev.key === "ArrowDown") self.ty -= step;
      else return;
      ev.preventDefault();
      self.apply();
    });
  };

  MM.View = View;
})(typeof window !== "undefined" ? window
   : (typeof module !== "undefined" && module.exports ? module.exports : this));

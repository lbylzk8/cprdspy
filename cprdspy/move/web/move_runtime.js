/*
 * cprdspy.move —— 浏览器侧 Canvas 运行时
 *
 * 两种工作模式：
 *   live   —— 通过 SSE (/events) 接收 Python 推来的绘图指令，
 *             把指针 / 键盘事件 POST 回 /event；
 *   static —— 单文件 HTML 导出：读取 window.__MOVE_SNAPSHOT__ 回放。
 *
 * 画布坐标与 Python 侧一致：x 向右、y 向下，原点在画布中心。
 * 所有图元常驻内存，绘制时按 z 排序；requestAnimationFrame 合并重绘，
 * 只有状态变化（dirty）时才真正画一帧。
 */
(function (global) {
  "use strict";

  var KEY_NAMES = {
    ArrowLeft: "Left",
    ArrowRight: "Right",
    ArrowUp: "Up",
    ArrowDown: "Down",
    " ": "space",
    Enter: "Return",
    Backspace: "BackSpace",
    Escape: "Escape",
    Tab: "Tab",
    Delete: "Delete",
    Insert: "Insert",
    Home: "Home",
    End: "End",
    PageUp: "Prior",
    PageDown: "Next",
    Shift: "Shift_L",
    Control: "Control_L",
    Alt: "Alt_L",
    CapsLock: "Caps_Lock"
  };
  for (var i = 1; i <= 12; i += 1) {
    KEY_NAMES["F" + i] = "F" + i;
  }

  function keyName(event) {
    var special = KEY_NAMES[event.key];
    if (special) return special;
    if (event.key && event.key.length === 1) return event.key;
    return event.key || null;
  }

  function Runtime(options) {
    this.canvas = document.getElementById("move-canvas");
    this.ctx = this.canvas.getContext("2d");
    this.badge = document.getElementById("move-badge");
    this.statusEl = document.getElementById("move-status");
    this.closedEl = document.getElementById("move-closed");
    this.staticMode = !!options.staticMode;

    this.items = new Map();
    this.bg = "#ffffff";
    this.bgpic = null;
    this.bgpicImg = null;
    this.view = { x1: 0, y1: 0, w: 1, h: 1 };
    this.autoRegion = true;
    this.dpr = Math.max(1, window.devicePixelRatio || 1);
    this.images = new Map();
    this.dirty = true;
    this.source = null;

    this._loop = this._loop.bind(this);
    this._installResize();
    this._installEvents();
    this.resizeCanvas(false);
    requestAnimationFrame(this._loop);
  }

  // -- 尺寸 ----------------------------------------------------------------

  Runtime.prototype._installResize = function () {
    var self = this;
    window.addEventListener("resize", function () {
      self.resizeCanvas(true);
    });
  };

  Runtime.prototype._autoView = function (w, h) {
    this.view = { x1: -w / 2, y1: -h / 2, w: w, h: h };
  };

  Runtime.prototype.resizeCanvas = function (report) {
    var w = Math.max(1, window.innerWidth);
    var h = Math.max(1, window.innerHeight);
    this.dpr = Math.max(1, window.devicePixelRatio || 1);
    this.canvas.width = Math.round(w * this.dpr);
    this.canvas.height = Math.round(h * this.dpr);
    this.canvas.style.width = w + "px";
    this.canvas.style.height = h + "px";
    if (this.autoRegion) this._autoView(w, h);
    this.dirty = true;
    if (report && !this.staticMode) this._post({ type: "resize", w: w, h: h });
  };

  // -- 与 Python 通信 -------------------------------------------------------

  Runtime.prototype._post = function (data) {
    try {
      fetch("/event", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(data),
        keepalive: true
      }).catch(function () {});
    } catch (err) {
      /* 忽略短暂断连 */
    }
  };

  Runtime.prototype._setStatus = function (text, live) {
    if (!this.badge) return;
    if (this.staticMode) {
      this.badge.hidden = true;
      return;
    }
    this.badge.hidden = false;
    this.badge.classList.toggle("stale", !live);
    if (this.statusEl) this.statusEl.textContent = text;
  };

  Runtime.prototype.connect = function () {
    var self = this;
    this._setStatus("正在连接…", false);
    try {
      var source = new EventSource("/events");
      this.source = source;
      source.onopen = function () {
        self._setStatus("已连接", true);
      };
      source.onerror = function () {
        self._setStatus("连接断开，正在重试…", false);
      };
      source.onmessage = function (event) {
        var op;
        try {
          op = JSON.parse(event.data);
        } catch (err) {
          return;
        }
        self.apply(op);
      };
    } catch (err) {
      this._setStatus("浏览器不支持 EventSource", false);
    }
  };

  // -- 指令 ----------------------------------------------------------------

  Runtime.prototype.apply = function (op) {
    if (!op || !op.op) return;
    switch (op.op) {
      case "init":
        this.items.clear();
        this.bg = op.bg || "#ffffff";
        this.bgpic = null;
        this.bgpicImg = null;
        this.autoRegion = true;
        this._autoView(window.innerWidth, window.innerHeight);
        if (op.title) document.title = op.title;
        this.dirty = true;
        break;
      case "bg":
        this.bg = op.color || "#ffffff";
        this.dirty = true;
        break;
      case "scroll":
        if (op.auto) {
          this.autoRegion = true;
          this._autoView(window.innerWidth, window.innerHeight);
        } else {
          this.autoRegion = false;
          this.view = {
            x1: op.x1,
            y1: op.y1,
            w: Math.max(1, op.x2 - op.x1),
            h: Math.max(1, op.y2 - op.y1)
          };
        }
        this.dirty = true;
        break;
      case "clear":
        this.items.clear();
        this.dirty = true;
        break;
      case "delete":
        this.items.delete(op.id);
        this.dirty = true;
        break;
      case "line":
      case "poly":
        if (op.pts && op.pts.length >= (op.op === "poly" ? 6 : 4)) {
          this.items.set(op.id, { kind: op.op, op: op });
        } else {
          this.items.delete(op.id);
        }
        this.dirty = true;
        break;
      case "text":
        this.items.set(op.id, { kind: "text", op: op });
        this.dirty = true;
        break;
      case "image":
        if (!op.src) {
          this.items.delete(op.id);
        } else {
          this._image(op.src);
          this.items.set(op.id, { kind: "image", op: op });
        }
        this.dirty = true;
        break;
      case "bgpic":
        this.bgpic = op.src || null;
        this.bgpicImg = op.src ? this._image(op.src) : null;
        this.dirty = true;
        break;
      case "title":
        document.title = op.text || "move";
        break;
      case "frame":
        this.dirty = true;
        break;
      case "close":
        this._showClosed();
        break;
      default:
        break;
    }
  };

  Runtime.prototype._image = function (src) {
    var cache = this.images.get(src);
    if (cache) return cache;
    var self = this;
    var img = new Image();
    img.onload = function () {
      self.dirty = true;
    };
    img.src = src;
    this.images.set(src, img);
    return img;
  };

  Runtime.prototype._showClosed = function () {
    if (this.closedEl) this.closedEl.hidden = false;
    this._setStatus("会话已结束", false);
    if (this.source) {
      try {
        this.source.close();
      } catch (err) {
        /* ignore */
      }
    }
  };

  // -- 事件 ----------------------------------------------------------------

  Runtime.prototype._installEvents = function () {
    var self = this;
    var sendPointer = function (kind, event) {
      if (self.staticMode) return;
      var rect = self.canvas.getBoundingClientRect();
      var x = event.clientX - rect.left + self.view.x1;
      var y = event.clientY - rect.top + self.view.y1;
      var button = event.button === 1 ? 2 : event.button === 2 ? 3 : 1;
      self._post({ type: "pointer", kind: kind, x: x, y: y, button: button });
    };

    window.addEventListener("pointerdown", function (event) {
      self.canvas.focus();
      sendPointer("press", event);
    });
    window.addEventListener("pointerup", function (event) {
      sendPointer("release", event);
    });
    window.addEventListener("pointermove", function (event) {
      if (event.buttons) sendPointer("motion", event);
    });

    window.addEventListener("keydown", function (event) {
      if (self.staticMode) return;
      if (event.ctrlKey || event.metaKey || event.altKey) return;
      var name = keyName(event);
      if (!name) return;
      if (event.key === " " || event.key === "Tab" ||
          event.key.indexOf("Arrow") === 0) {
        event.preventDefault();
      }
      self._post({ type: "key", kind: "press", key: name });
    });
    window.addEventListener("keyup", function (event) {
      if (self.staticMode) return;
      if (event.ctrlKey || event.metaKey || event.altKey) return;
      var name = keyName(event);
      if (name) self._post({ type: "key", kind: "release", key: name });
    });
  };

  // -- 绘制 ----------------------------------------------------------------

  Runtime.prototype._loop = function () {
    if (this.dirty) {
      this.dirty = false;
      try {
        this._draw();
      } catch (err) {
        /* 单帧错误不应终止循环 */
        console.error("move draw error:", err);
      }
    }
    requestAnimationFrame(this._loop);
  };

  Runtime.prototype._draw = function () {
    var ctx = this.ctx;
    var dpr = this.dpr;
    var view = this.view;

    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.fillStyle = this.bg;
    ctx.fillRect(0, 0, this.canvas.width, this.canvas.height);

    if (this.bgpicImg && this.bgpicImg.complete && this.bgpicImg.naturalWidth) {
      ctx.drawImage(this.bgpicImg, -view.x1, -view.y1, view.w, view.h);
    }

    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.translate(-view.x1, -view.y1);
    ctx.lineJoin = "round";
    ctx.lineCap = "round";

    var entries = Array.from(this.items.values());
    entries.sort(function (a, b) {
      var za = a.op.z || 0;
      var zb = b.op.z || 0;
      if (za !== zb) return za - zb;
      return (a.op.id || 0) - (b.op.id || 0);
    });

    for (var i = 0; i < entries.length; i += 1) {
      this._drawItem(ctx, entries[i]);
    }
  };

  Runtime.prototype._drawItem = function (ctx, entry) {
    var op = entry.op;
    if (entry.kind === "line") {
      var pts = op.pts;
      if (!pts || pts.length < 4) return;
      ctx.beginPath();
      ctx.moveTo(pts[0], pts[1]);
      for (var i = 2; i < pts.length; i += 2) ctx.lineTo(pts[i], pts[i + 1]);
      ctx.strokeStyle = op.color || "#000";
      ctx.lineWidth = Math.max(0.1, op.width || 1);
      if (op.color === "none") return;
      ctx.stroke();
      return;
    }

    if (entry.kind === "poly") {
      var poly = op.pts;
      if (!poly || poly.length < 6) return;
      ctx.beginPath();
      ctx.moveTo(poly[0], poly[1]);
      for (var j = 2; j < poly.length; j += 2) ctx.lineTo(poly[j], poly[j + 1]);
      ctx.closePath();
      if (op.fill && op.fill !== "none") {
        ctx.fillStyle = op.fill;
        ctx.fill();
      }
      if (op.outline && op.outline !== "none") {
        ctx.strokeStyle = op.outline;
        ctx.lineWidth = Math.max(0.1, op.width || 1);
        ctx.stroke();
      }
      return;
    }

    if (entry.kind === "text") {
      var f = op.font || ["Arial", 8, "normal"];
      var style = String(f[2] || "normal").toLowerCase();
      var prefix = "";
      if (style === "bold") prefix = "bold ";
      else if (style === "italic" || style === "oblique") prefix = "italic ";
      ctx.font = prefix + f[1] + 'px "' + f[0] + '", sans-serif';
      ctx.fillStyle = op.color || "#000";
      ctx.textAlign = op.align === "center" ? "center" : op.align === "right" ? "right" : "left";
      ctx.textBaseline = "bottom";
      ctx.fillText(op.text, op.x, op.y);
      return;
    }

    if (entry.kind === "image") {
      var img = this._image(op.src);
      if (!img.complete || !img.naturalWidth) return;
      var w = op.w || img.naturalWidth;
      var h = op.h || img.naturalHeight;
      ctx.drawImage(img, op.x - w / 2, op.y - h / 2, w, h);
    }
  };

  // -- 入口 ----------------------------------------------------------------

  function start() {
    var staticMode = !!global.__MOVE_STATIC__;
    var runtime = new Runtime({ staticMode: staticMode });

    if (staticMode) {
      var snapshot = global.__MOVE_SNAPSHOT__ || [];
      for (var i = 0; i < snapshot.length; i += 1) {
        runtime.apply(snapshot[i]);
      }
      if (runtime.closedEl) runtime.closedEl.hidden = true;
      if (runtime.badge) runtime.badge.hidden = true;
    } else {
      runtime.connect();
      window.addEventListener("beforeunload", function () {
        try {
          navigator.sendBeacon("/bye", "{}");
        } catch (err) {
          /* ignore */
        }
      });
    }
    return runtime;
  }

  global.MoveRuntime = { start: start };
})(window);

import { applyMatrix, boundsOfPoints, composeMatrix, unionBounds } from './math.js';

let uid = 0;

const IDENTITY = [1, 0, 0, 1, 0, 0];

function copyPoint(p) {
  return [Number(p[0]) || 0, Number(p[1]) || 0];
}

export class Node {
  constructor(opts = {}) {
    this.id = ++uid;
    this.name = opts.name ?? '';
    this.visible = opts.visible !== false;
    this.opacity = opts.opacity ?? 1;
    const t = opts.transform || {};
    this.transform = {
      x: t.x ?? 0,
      y: t.y ?? 0,
      rotation: t.rotation ?? 0,
      scaleX: t.scaleX ?? t.scale ?? 1,
      scaleY: t.scaleY ?? t.scale ?? 1,
      pivotX: t.pivotX ?? 0,
      pivotY: t.pivotY ?? 0,
    };
    this.parent = null;
    this.userData = opts.userData || {};
    this.meta = opts.meta || {};
  }

  get matrix() {
    const t = this.transform;
    const c = Math.cos(t.rotation);
    const s = Math.sin(t.rotation);
    const a = c * t.scaleX;
    const b = s * t.scaleX;
    const cc = -s * t.scaleY;
    const d = c * t.scaleY;
    return [
      a,
      b,
      cc,
      d,
      t.x + t.pivotX - (a * t.pivotX + cc * t.pivotY),
      t.y + t.pivotY - (b * t.pivotX + d * t.pivotY),
    ];
  }

  get worldMatrix() {
    let m = this.matrix;
    let p = this.parent;
    while (p) {
      m = composeMatrix(p.matrix, m);
      p = p.parent;
    }
    return m;
  }

  setTransform(patch = {}) {
    Object.assign(this.transform, patch);
    return this;
  }

  translate(x, y = 0) {
    this.transform.x += x;
    this.transform.y += y;
    return this;
  }

  rotate(radians) {
    this.transform.rotation += radians;
    return this;
  }

  scale(sx, sy = sx) {
    this.transform.scaleX *= sx;
    this.transform.scaleY *= sy;
    return this;
  }

  setPivot(x, y = 0) {
    this.transform.pivotX = x;
    this.transform.pivotY = y;
    return this;
  }

  localBounds() {
    return { minX: 0, minY: 0, maxX: 0, maxY: 0 };
  }

  cornersOfLocalBounds() {
    const b = this.localBounds();
    return [
      [b.minX, b.minY],
      [b.maxX, b.minY],
      [b.maxX, b.maxY],
      [b.minX, b.maxY],
    ];
  }

  boundsInParent() {
    return boundsOfPoints(this.cornersOfLocalBounds().map((p) => applyMatrix(this.matrix, p)));
  }

  bounds() {
    return this.boundsInParent();
  }

  worldBounds() {
    const m = this.worldMatrix;
    return boundsOfPoints(this.cornersOfLocalBounds().map((p) => applyMatrix(m, p)));
  }

  clone() {
    return new Node({
      name: this.name,
      visible: this.visible,
      opacity: this.opacity,
      transform: { ...this.transform },
      userData: structuredCloneSafe(this.userData),
      meta: { ...this.meta },
    });
  }
}

function structuredCloneSafe(value) {
  if (value == null) return value;
  try {
    if (typeof structuredClone === 'function') return structuredClone(value);
  } catch (e) {
    // fall through
  }
  try {
    return JSON.parse(JSON.stringify(value));
  } catch (e) {
    return value;
  }
}

function normalizePolylines(input, closedDefault = false, colors = null) {
  if (!input || !input.length) return [];
  const first = input[0];
  if (Array.isArray(first) && typeof first[0] === 'number') {
    return [{ points: input.map(copyPoint), closed: !!closedDefault, color: colors?.[0] }];
  }
  if (first && Array.isArray(first.points)) {
    return input.map((line, i) => ({
      points: (line.points || []).map(copyPoint),
      closed: line.closed ?? closedDefault,
      color: line.color ?? colors?.[i],
    }));
  }
  return input.map((line, i) => ({
    points: (line || []).map(copyPoint),
    closed: !!closedDefault,
    color: colors?.[i],
  }));
}

export class Shape extends Node {
  constructor(opts = {}) {
    super(opts);
    this.kind = opts.kind || (opts.points && !opts.polylines ? 'points' : 'paths');
    this.style = opts.style || {};
    this.polylines = normalizePolylines(opts.polylines, opts.closed ?? false, opts.colors);
    this.points = opts.points ? opts.points.map(copyPoint) : this.kind === 'points' ? (this.polylines[0]?.points || []) : null;
    this.pointColors = opts.pointColors || null;
    this.closed = opts.closed ?? false;
    if (this.points && this.kind === 'paths' && !this.polylines.length) this.kind = 'points';
  }

  get vertexCount() {
    if (this.kind === 'points') return this.points?.length || 0;
    return this.polylines.reduce((n, line) => n + line.points.length, 0);
  }

  localBounds() {
    if (this.kind === 'points') return boundsOfPoints(this.points || []);
    const list = this.polylines.map((line) => boundsOfPoints(line.points));
    return unionBounds(list);
  }

  forEachPolyline(fn) {
    for (const line of this.polylines) fn(line);
    return this;
  }

  setStyle(patch = {}) {
    Object.assign(this.style, patch);
    return this;
  }

  clone() {
    return new Shape({
      name: this.name,
      visible: this.visible,
      opacity: this.opacity,
      transform: { ...this.transform },
      userData: structuredCloneSafe(this.userData),
      meta: { ...this.meta },
      kind: this.kind,
      style: { ...this.style },
      polylines: this.polylines.map((line) => ({
        points: line.points.map(copyPoint),
        closed: line.closed,
        color: line.color,
      })),
      points: this.points ? this.points.map(copyPoint) : null,
      pointColors: this.pointColors ? [...this.pointColors] : null,
      closed: this.closed,
    });
  }
}

export class Group extends Node {
  constructor(opts = {}) {
    super(opts);
    this.children = [];
    if (opts.children) this.add(...opts.children);
  }

  add(...items) {
    const stack = [...items];
    while (stack.length) {
      const item = stack.shift();
      if (item == null) continue;
      if (Array.isArray(item)) {
        stack.unshift(...item);
        continue;
      }
      if (!(item instanceof Node)) {
        throw new TypeError('Group.add 只接受 Node / Group / Shape 或其数组');
      }
      item.parent = this;
      this.children.push(item);
    }
    return this;
  }

  remove(child) {
    const idx = this.children.indexOf(child);
    if (idx >= 0) {
      this.children.splice(idx, 1);
      child.parent = null;
    }
    return this;
  }

  clear() {
    for (const child of this.children) child.parent = null;
    this.children.length = 0;
    return this;
  }

  get length() {
    return this.children.length;
  }

  get first() {
    return this.children[0] || null;
  }

  get last() {
    return this.children[this.children.length - 1] || null;
  }

  forEach(fn) {
    this.children.forEach(fn);
    return this;
  }

  [Symbol.iterator]() {
    return this.children[Symbol.iterator]();
  }

  localBounds() {
    return unionBounds(this.children.map((child) => child.boundsInParent()));
  }

  clone() {
    const g = new Group({
      name: this.name,
      visible: this.visible,
      opacity: this.opacity,
      transform: { ...this.transform },
      userData: structuredCloneSafe(this.userData),
      meta: { ...this.meta },
    });
    g.add(this.children.map((child) => child.clone()));
    return g;
  }
}

export class Scene extends Group {
  constructor(opts = {}) {
    super(opts);
    this.background = opts.background ?? null;
  }
}

export function shapePolyline(points, opts = {}) {
  return new Shape({ polylines: [points], closed: opts.closed ?? false, style: opts.style || {}, name: opts.name, transform: opts.transform, meta: opts.meta });
}

export function shapePoints(points, opts = {}) {
  return new Shape({ points, kind: 'points', style: opts.style || {}, name: opts.name, transform: opts.transform, pointColors: opts.pointColors, meta: opts.meta });
}

export function groupOf(...items) {
  return new Group().add(...items);
}

export function iterateNodes(node, fn) {
  fn(node);
  if (node instanceof Group) node.children.forEach((child) => iterateNodes(child, fn));
}

export function flattenShapes(node, matrix = IDENTITY, opacity = 1) {
  const out = [];
  if (!node.visible) return out;
  const world = composeMatrix(matrix, node.matrix);
  const alpha = opacity * (node.opacity ?? 1);
  if (node instanceof Shape) {
    const points = (pts) => pts.map((p) => applyMatrix(world, p));
    if (node.kind === 'points') {
      out.push({
        shape: node,
        kind: 'points',
        points: points(node.points || []),
        style: node.style,
        pointColors: node.pointColors,
        opacity: alpha,
      });
    } else {
      out.push({
        shape: node,
        kind: 'paths',
        polylines: node.polylines.map((line) => ({
          points: points(line.points),
          closed: line.closed,
          color: line.color,
        })),
        style: node.style,
        opacity: alpha,
        closed: node.closed,
      });
    }
  }
  if (node instanceof Group) {
    for (const child of node.children) out.push(...flattenShapes(child, world, alpha));
  }
  return out;
}
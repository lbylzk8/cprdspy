import { flattenShapes } from '../core/node.js';
import { parseColor } from '../core/color.js';
import { sceneCurves, sceneLineSegments } from './linesGeometry.js';

function colorOf(THREE, rgb) {
  return new THREE.Color(rgb[0], rgb[1], rgb[2]);
}

function pointsArray(points, scale, z = 0) {
  const arr = new Float32Array(points.length * 3);
  for (let i = 0; i < points.length; i++) {
    const p = points[i];
    arr[i * 3] = p[0] * scale;
    arr[i * 3 + 1] = p[1] * scale;
    arr[i * 3 + 2] = (p[2] ?? z) * scale;
  }
  return arr;
}

function lineMaterial(THREE, rgba, opacity, linewidth, opts) {
  return new THREE.LineBasicMaterial({
    color: colorOf(THREE, rgba),
    transparent: opacity < 1,
    opacity,
    linewidth,
    depthWrite: opts.depthWrite ?? false,
  });
}

/**
 * 把 cprds 场景转成 three.js Group。three 通过参数传入，库本身不依赖 three。
 *   const group = toThreeObject(scene, THREE, { scale: 1 });
 *   scene3.add(group);
 */
export function toThreeObject(scene, THREE, opts = {}) {
  if (!THREE) throw new Error('toThreeObject: 需要传入 THREE 命名空间');
  const scale = opts.scale ?? 1;
  const z = opts.z ?? 0;
  const group = new THREE.Group();

  for (const item of flattenShapes(scene)) {
    const style = item.style || {};
    const baseOpacity = (item.opacity ?? 1) * (style.alpha ?? 1);
    if (baseOpacity <= 0.002) continue;

    if (item.kind === 'paths') {
      for (const line of item.polylines) {
        if (!line.points || line.points.length < 2) continue;
        const color = parseColor(line.color ?? style.color ?? '#0f0');
        const rgba = [color[0] / 255, color[1] / 255, color[2] / 255];
        const opacity = baseOpacity * color[3];
        const geometry = new THREE.BufferGeometry();
        geometry.setAttribute('position', new THREE.BufferAttribute(pointsArray(line.points, scale, z), 3));
        const material = lineMaterial(THREE, rgba, opacity, style.linewidth ?? 1, opts);
        const object = line.closed
          ? new THREE.LineLoop(geometry, material)
          : new THREE.Line(geometry, material);
        object.userData = { name: item.shape.name, kind: 'line' };
        group.add(object);
      }
    } else if (item.kind === 'points') {
      if (!item.points.length) continue;
      const geometry = new THREE.BufferGeometry();
      geometry.setAttribute('position', new THREE.BufferAttribute(pointsArray(item.points, scale, z), 3));
      const first = item.pointColors?.[0] ?? style.color ?? '#1f77b4';
      const color = parseColor(first);
      const material = new THREE.PointsMaterial({
        color: colorOf(THREE, [color[0] / 255, color[1] / 255, color[2] / 255]),
        size: style.markersize ?? 5,
        sizeAttenuation: false,
        transparent: baseOpacity < 1,
        opacity: baseOpacity,
        depthWrite: false,
      });
      const points = new THREE.Points(geometry, material);
      points.userData = { name: item.shape.name, kind: 'points' };
      group.add(points);
    }
  }
  return group;
}

export const sceneToThreeGroup = toThreeObject;

/** 合并为单个 LineSegments（大数据量时更快，颜色写在顶点里）。 */
export function toThreeLineSegments(scene, THREE, opts = {}) {
  if (!THREE) throw new Error('toThreeLineSegments: 需要传入 THREE 命名空间');
  const { positions, colors, segmentCount } = sceneLineSegments(scene);
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(positions, 3));
  geometry.setAttribute('color', new THREE.BufferAttribute(colors, 4));
  const material = new THREE.LineBasicMaterial({
    vertexColors: true,
    transparent: true,
    opacity: opts.opacity ?? 1,
    depthWrite: false,
  });
  const lines = new THREE.LineSegments(geometry, material);
  lines.userData = { segmentCount };
  return lines;
}

/** 把 [[x,y,z]] 或 {points:[[x,y,z]]} 的 3D 曲线转成 three.js Line。 */
export function curve3DToObject(curve, THREE, opts = {}) {
  if (!THREE) throw new Error('curve3DToObject: 需要传入 THREE 命名空间');
  const pts = Array.isArray(curve) ? curve : curve.points || [];
  const scale = opts.scale ?? 1;
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(pointsArray(pts, scale), 3));
  const color = parseColor(opts.color ?? curve.color ?? '#0f0');
  const material = new THREE.LineBasicMaterial({
    color: colorOf(THREE, [color[0] / 255, color[1] / 255, color[2] / 255]),
    transparent: (opts.opacity ?? 1) < 1,
    opacity: opts.opacity ?? 1,
    depthWrite: false,
  });
  return new THREE.Line(geometry, material);
}

export { sceneCurves, sceneLineSegments };
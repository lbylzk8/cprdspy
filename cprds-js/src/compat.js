// Python (CPR_matplotlib) 风格别名：camelCase → snake_case。
// 便于从 Python 代码几乎逐行迁移。

export {
  arcDot as arc_dot,
  arcDotInverse as arc_dot_inverse,
  arcPoint as arc_point,
  arcPointInverse as arc_point_inverse,
  arcPointPoints as arc_point_points,
  arcPoints as arc_points,
  arcInverse as arc_inverse,
  arcRotate as arc_rotate,
  ovalArc as oval_arc,
  ovalArcPoints as oval_arc_points,
} from './geometry/arc.js';

export { toSVG as to_svg, downloadSVG as download_svg } from './render2d/svg.js';

export {
  circleFill as circle_fill,
  circleP as circle_p,
  circleRadius as circle_radius,
  concentricCircles as concentric_circles,
  concentricCirclesFill as concentric_circles_fill,
  concentricEllipse as concentric_ellipse,
  concentricEllipseFill as concentric_ellipse_fill,
  drawCircle as draw_circle,
  ellipseFill as ellipse_fill,
  ellipsePointsOf as ellipse_points,
} from './geometry/circle.js';

export {
  drawDots as draw_dots,
  drawNDotsArray as draw_n_dots_array,
  drawNDotsArrayInner as draw_n_dots_array_inner,
  drawNDotsArrayOuter as draw_n_dots_array_outer,
  nDots as n_dots,
  nDotsArray as n_dots_array,
  nDotsArrayInner as n_dots_array_inner,
  nDotsArrayInnerRotate as n_dots_array_inner_rotate,
  nDotsArrayOuter as n_dots_array_outer,
  nDotsArrayOuterRotate as n_dots_array_outer_rotate,
  nDotsArrayPoints as n_dots_array_points,
  nDotsPoints as n_dots_points,
  resolveDirection as resolve_direction,
  resolveShape as resolve_shape,
} from './geometry/dots.js';

export {
  connectAll as connect_all,
  connectAllWithPoints as connect_all_with_points,
  connectInOrder as connect_in_order,
  connectLikeMetatron as connect_like_metatron,
  connectWithPoints as connect_with_points,
  drawKrystalCube as draw_krystal_cube,
  drawLines as draw_lines,
  drawMetatronCube as draw_metatron_cube,
  drawMultiPolygon as draw_multi_polygon,
  drawSwastika as draw_swastika,
  drawSwastikas as draw_swastikas,
  krystalCube as krystal_cube,
  metatronCube as metatron_cube,
  multiPolygon as multi_polygon,
  nPoints as n_points,
  swastikaLines as swastika_lines,
  swastikaPoints as swastika_points,
} from './geometry/lines.js';

export {
  flowerFill as flower_fill,
  flowerPetal as flower_petal,
  flowerPetalFill as flower_petal_fill,
  flowersFill as flowers_fill,
  ovalFlower as oval_flower,
  ovalFlowerA as oval_flower_a,
  ovalFlowerAFill as oval_flower_a_fill,
  ovalFlowerFill as oval_flower_fill,
  ovalPetal as oval_petal,
  ovalPetalA as oval_petal_a,
  ovalPetalFill as oval_petal_fill,
} from './geometry/flower.js';

export {
  flowerAny as flower_any,
  flowerAnyFill as flower_any_fill,
  flowersAny as flowers_any,
  flowersAnyFill as flowers_any_fill,
  petalAny as petal_any,
  petalAnyFill as petal_any_fill,
} from './geometry/flowerAny.js';

export {
  flowersAnyReg as flowers_any_reg,
  flowersAnyRegFill as flowers_any_reg_fill,
  flowersAnyRot as flowers_any_rot,
  flowersAnyRotFill as flowers_any_rot_fill,
  flowersReg as flowers_reg,
  flowersRegFill as flowers_reg_fill,
  flowersRot as flowers_rot,
  flowersRotFill as flowers_rot_fill,
} from './geometry/flowerVariants.js';

export {
  callaPetal as calla_petal,
  logSpiral as log_spiral,
  logSpiralPoints as log_spiral_points,
  nSpiral as n_spiral,
  nSpirals as n_spirals,
} from './geometry/spiral.js';

export {
  starFill as star_fill,
  starsFill as stars_fill,
} from './geometry/star.js';

export {
  waveAri as wave_ari,
  waveAriFill as wave_ari_fill,
  waveFill as wave_fill,
  waveGeo as wave_geo,
  waveGeoFill as wave_geo_fill,
  waveWave as wave_wave,
  waveWaveFill as wave_wave_fill,
} from './geometry/wave.js';

export {
  cycliodRing as cycliod_ring,
  cycloidPoints as cycloid_points,
  cycloidRing as cycloid_ring,
  cycloidRingPoints as cycloid_ring_points,
  fourier as fourier_curve,
  fourier3D as fourier_3d,
  fourierCopilot as fourier_copilot,
  fourierCopilotPoints as fourier_copilot_points,
  fourierPoints as fourier_points,
  fourierR as fourier_r,
  fourierRPoints as fourier_r_points,
  hyperFourier as hyper_fourier,
} from './geometry/cycloid.js';

export {
  normalizeColor as normalize_color,
  parseColor as parse_color,
  rgbString as rgb_string,
  withAlpha as with_alpha,
} from './core/color.js';

export {
  colorAt as color_at,
  makeColorMap as make_color_map,
  normalizeValues as normalize_values,
} from './core/colormap.js';

export {
  largeFirst as large_first,
  resolveColorMatrix as resolve_color_matrix,
  isSingleColor as is_single_color,
} from './core/palette.js';

export {
  resolveColorBy as resolve_color_by,
  pointMeasures as point_measures,
  segmentMeasures as segment_measures,
  resolvePointColors as resolve_point_colors,
  resolveSegmentColors as resolve_segment_colors,
} from './core/coloring.js';

export {
  compileFormula as compile_formula,
  formulaFn as formula_fn,
} from './core/formula.js';

export {
  shapePolyline as shape_polyline,
  shapePoints as shape_points,
  groupOf as group_of,
  iterateNodes as iterate_nodes,
  flattenShapes as flatten_shapes,
} from './core/node.js';

export {
  genAllArcs as gen_all_arcs,
  petalArcs as petal_arcs,
  arcPolyline as arc_polyline,
  petalTraceOutline as petal_trace_outline,
  rayArcIntersect as ray_arc_intersect,
  analyticalOutline as analytical_outline,
  flowerOutline as flower_outline,
  arcsGroup as arcs_group,
} from './fourier/outline.js';

export {
  polarPetalPoints as polar_petal_points,
  fourierPolarPetal as fourier_polar_petal,
  polarPreset as polar_preset,
  cartesianPetalPoints as cartesian_petal_points,
  fourierCartesianPetal as fourier_cartesian_petal,
  cartesianPreset as cartesian_preset,
  complexPetalPoints as complex_petal_points,
  fourierComplexPetal as fourier_complex_petal,
  complexPetalPreset as complex_petal_preset,
} from './fourier/petals.js';

export {
  autoFlowerCoeffs as auto_flower_coeffs,
  complexFlowerPoints as complex_flower_points,
  fourierComplexFlower as fourier_complex_flower,
  complexFlowerPreset as complex_flower_preset,
  fourierFlower as fourier_flower,
  fourierFlowers as fourier_flowers,
  fourierFlowerOf as fourier_flower_of,
  epicycleGroup as epicycle_group,
} from './fourier/flower.js';

export {
  normalizeCoeffs as normalize_coeffs,
  reconstructAt as reconstruct_at,
  reconstructCurve as reconstruct_curve,
  epicycleState as epicycle_state,
  sortByAmp as sort_by_amp,
  cartesianToComplex as cartesian_to_complex,
  coeffsToObject as coeffs_to_object,
  complexToCartesian as complex_to_cartesian,
  cAbs as c_abs,
  cAdd as c_add,
  cArg as c_arg,
  cExp as c_exp,
  cFromPolar as c_from_polar,
  cMul as c_mul,
  cMulExp as c_mul_exp,
  cScale as c_scale,
  cSub as c_sub,
} from './fourier/complex.js';
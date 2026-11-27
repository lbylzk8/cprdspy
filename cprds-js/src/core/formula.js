/**
 * 安全公式求值器（不使用 eval / new Function）。
 * 支持：数字、i、n、r、R[i]、+ - * / ^、括号、逗号，以及常用函数
 * sin cos tan asin acos atan sqrt abs exp log floor ceil round min max pow。
 */
const FUNCS = {
  sin: Math.sin,
  cos: Math.cos,
  tan: Math.tan,
  asin: Math.asin,
  acos: Math.acos,
  atan: Math.atan,
  atan2: Math.atan2,
  sqrt: Math.sqrt,
  abs: Math.abs,
  exp: Math.exp,
  log: Math.log,
  log2: Math.log2,
  log10: Math.log10,
  floor: Math.floor,
  ceil: Math.ceil,
  round: Math.round,
  min: Math.min,
  max: Math.max,
  pow: Math.pow,
  sign: Math.sign,
  hypot: Math.hypot,
};

function tokenize(src) {
  const tokens = [];
  let i = 0;
  const s = String(src);
  while (i < s.length) {
    const c = s[i];
    if (/\s/.test(c)) {
      i++;
      continue;
    }
    if (/[0-9.]/.test(c)) {
      let j = i;
      while (j < s.length && /[0-9.eE]/.test(s[j])) {
        if ((s[j] === 'e' || s[j] === 'E') && (s[j + 1] === '+' || s[j + 1] === '-')) j++;
        j++;
      }
      tokens.push({ type: 'number', value: Number(s.slice(i, j)) });
      i = j;
      continue;
    }
    if (/[a-zA-Z_]/.test(c)) {
      let j = i;
      while (j < s.length && /[a-zA-Z0-9_]/.test(s[j])) j++;
      tokens.push({ type: 'name', value: s.slice(i, j) });
      i = j;
      continue;
    }
    if (c === '*' && s[i + 1] === '*') {
      tokens.push({ type: 'op', value: '^' });
      i += 2;
      continue;
    }
    if ('+-*/^(),[]'.includes(c)) {
      tokens.push({ type: 'op', value: c });
      i++;
      continue;
    }
    throw new Error(`公式中包含非法字符: ${c}`);
  }
  return tokens;
}

export function compileFormula(expression) {
  if (typeof expression === 'function') return expression;
  if (typeof expression === 'number') return () => expression;
  if (typeof expression !== 'string') throw new Error('公式必须是字符串、数字或函数');

  const tokens = tokenize(expression);
  let pos = 0;
  const peek = () => tokens[pos];
  const eat = (value) => {
    const t = tokens[pos];
    if (!t || t.value !== value) throw new Error(`公式解析失败：期待 ${value}`);
    pos++;
    return t;
  };

  function parseExpr() {
    let left = parseTerm();
    while (peek() && (peek().value === '+' || peek().value === '-')) {
      const op = tokens[pos++].value;
      const right = parseTerm();
      const prev = left;
      left = op === '+' ? (env) => prev(env) + right(env) : (env) => prev(env) - right(env);
    }
    return left;
  }

  function parseTerm() {
    let left = parsePower();
    while (peek() && (peek().value === '*' || peek().value === '/')) {
      const op = tokens[pos++].value;
      const right = parsePower();
      const prev = left;
      left = op === '*' ? (env) => prev(env) * right(env) : (env) => prev(env) / right(env);
    }
    return left;
  }

  function parsePower() {
    let left = parseUnary();
    if (peek() && peek().value === '^') {
      pos++;
      const right = parsePower();
      const prev = left;
      left = (env) => prev(env) ** right(env);
    }
    return left;
  }

  function parseUnary() {
    if (peek() && peek().value === '-') {
      pos++;
      const inner = parseUnary();
      return (env) => -inner(env);
    }
    if (peek() && peek().value === '+') {
      pos++;
      return parseUnary();
    }
    return parseAtom();
  }

  function parseAtom() {
    const t = peek();
    if (!t) throw new Error('公式意外结束');
    if (t.type === 'number') {
      pos++;
      return () => t.value;
    }
    if (t.type === 'op' && t.value === '(') {
      pos++;
      const inner = parseExpr();
      eat(')');
      return inner;
    }
    if (t.type === 'name') {
      const name = t.value;
      pos++;
      if (name === 'pi') return () => Math.PI;
      if (name === 'e') return () => Math.E;
      if (name === 'R' && peek() && peek().value === '[') {
        pos++;
        const indexFn = parseExpr();
        eat(']');
        return (env) => env.R[Math.round(indexFn(env))] ?? 0;
      }
      if (peek() && peek().value === '(') {
        const fn = FUNCS[name];
        if (!fn) throw new Error(`未知函数: ${name}`);
        pos++;
        const args = [];
        if (peek() && peek().value !== ')') {
          args.push(parseExpr());
          while (peek() && peek().value === ',') {
            pos++;
            args.push(parseExpr());
          }
        }
        eat(')');
        return (env) => fn(...args.map((a) => a(env)));
      }
      if (name === 'i' || name === 'n' || name === 'r') {
        return (env) => env[name];
      }
      throw new Error(`未知标识符: ${name}`);
    }
    throw new Error(`公式解析失败：意外的符号 ${t.value}`);
  }

  const ast = parseExpr();
  if (pos !== tokens.length) throw new Error('公式解析失败：存在多余内容');

  return (env = {}) => ast({ i: 0, n: 0, r: 0, R: [], ...env });
}

/** 生成便于使用的求值函数：f(i, r, R)。 */
export function formulaFn(expression) {
  const fn = compileFormula(expression);
  return (i = 0, r = 0, R = []) => fn({ i, n: R.length, r, R });
}
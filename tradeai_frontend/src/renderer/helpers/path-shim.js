const getPath = () => {
  if (typeof window !== 'undefined' && window.require) {
    try {
      return window.require('path');
    } catch (e) {
      return null;
    }
  }
  return null;
};

// Proxy handler to dynamically access path methods
const pathProxy = new Proxy({}, {
  get: (target, prop) => {
    const path = getPath();
    if (path && path[prop]) {
      const val = path[prop];
      return typeof val === 'function' ? val.bind(path) : val;
    }
    return undefined;
  }
});

export const join = (...args) => pathProxy.join(...args);
export const resolve = (...args) => pathProxy.resolve(...args);
export const dirname = (...args) => pathProxy.dirname(...args);
export const basename = (...args) => pathProxy.basename(...args);
export const extname = (...args) => pathProxy.extname(...args);
export const sep = pathProxy.sep;
export const delimiter = pathProxy.delimiter;
export const parse = (...args) => pathProxy.parse(...args);
export const format = (...args) => pathProxy.format(...args);
export const isAbsolute = (...args) => pathProxy.isAbsolute(...args);
export const relative = (...args) => pathProxy.relative(...args);
export const normalize = (...args) => pathProxy.normalize(...args);

export default pathProxy;

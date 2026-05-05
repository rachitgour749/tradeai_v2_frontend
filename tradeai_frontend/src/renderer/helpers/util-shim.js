const getUtil = () => {
  if (typeof window !== 'undefined' && window.require) {
    try {
      return window.require('util');
    } catch (e) {
      return null;
    }
  }
  return null;
};

// Proxy handler to dynamically access util methods
const utilProxy = new Proxy({}, {
  get: (target, prop) => {
    const util = getUtil();
    if (util && util[prop]) {
      const val = util[prop];
      return typeof val === 'function' ? val.bind(util) : val;
    }
    return undefined;
  }
});

export const promisify = (...args) => utilProxy.promisify(...args);
export const inherits = (...args) => utilProxy.inherits(...args);
export const format = (...args) => utilProxy.format(...args);
export const inspect = (...args) => utilProxy.inspect(...args);
export const isDeepStrictEqual = (...args) => utilProxy.isDeepStrictEqual(...args);
export const callbackify = (...args) => utilProxy.callbackify(...args);
export const debuglog = (...args) => utilProxy.debuglog(...args);
export const deprecate = (...args) => utilProxy.deprecate(...args);
export const types = utilProxy.types;
export const TextDecoder = utilProxy.TextDecoder;
export const TextEncoder = utilProxy.TextEncoder;

export default utilProxy;

const getOs = () => {
  if (typeof window !== 'undefined' && window.require) {
    try {
      return window.require('os');
    } catch (e) {
      return null;
    }
  }
  return null;
};

// Proxy handler to dynamically access os methods
const osProxy = new Proxy({}, {
  get: (target, prop) => {
    const os = getOs();
    if (os && os[prop]) {
      const val = os[prop];
      return typeof val === 'function' ? val.bind(os) : val;
    }
    return undefined;
  }
});

export const homedir = (...args) => osProxy.homedir(...args);
export const platform = (...args) => osProxy.platform(...args);
export const arch = (...args) => osProxy.arch(...args);
export const release = (...args) => osProxy.release(...args);
export const tmpdir = (...args) => osProxy.tmpdir(...args);
export const totalmem = (...args) => osProxy.totalmem(...args);
export const freemem = (...args) => osProxy.freemem(...args);
export const cpus = (...args) => osProxy.cpus(...args);
export const networkInterfaces = (...args) => osProxy.networkInterfaces(...args);

export default osProxy;

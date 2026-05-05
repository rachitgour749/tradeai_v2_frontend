const getCp = () => {
  if (typeof window !== 'undefined' && window.require) {
    try {
      return window.require('child_process');
    } catch (e) {
      return null;
    }
  }
  return null;
};

// Proxy handler to dynamically access child_process methods
const cpProxy = new Proxy({}, {
  get: (target, prop) => {
    const cp = getCp();
    if (cp && cp[prop]) {
      const val = cp[prop];
      return typeof val === 'function' ? val.bind(cp) : val;
    }
    return undefined;
  }
});

export const spawn = (...args) => cpProxy.spawn(...args);
export const exec = (...args) => cpProxy.exec(...args);
export const execFile = (...args) => cpProxy.execFile(...args);
export const fork = (...args) => cpProxy.fork(...args);
export const spawnSync = (...args) => cpProxy.spawnSync(...args);
export const execSync = (...args) => cpProxy.execSync(...args);
export const execFileSync = (...args) => cpProxy.execFileSync(...args);

export default cpProxy;

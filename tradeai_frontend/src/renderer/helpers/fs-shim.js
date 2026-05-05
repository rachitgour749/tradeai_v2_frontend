const getFs = () => {
  if (typeof window !== 'undefined' && window.require) {
    try {
      return window.require('fs');
    } catch (e) {
      return null;
    }
  }
  return null;
};

// Proxy handler to dynamically access fs methods
const fsProxy = new Proxy({}, {
  get: (target, prop) => {
    const fs = getFs();
    if (fs && fs[prop]) {
      const val = fs[prop];
      return typeof val === 'function' ? val.bind(fs) : val;
    }
    return undefined;
  }
});

export const readFileSync = (...args) => fsProxy.readFileSync(...args);
export const writeFileSync = (...args) => fsProxy.writeFileSync(...args);
export const existsSync = (...args) => fsProxy.existsSync(...args);
export const unlinkSync = (...args) => fsProxy.unlinkSync(...args);
export const mkdirSync = (...args) => fsProxy.mkdirSync(...args);
export const appendFileSync = (...args) => fsProxy.appendFileSync(...args);
export const readFile = (...args) => fsProxy.readFile(...args);
export const writeFile = (...args) => fsProxy.writeFile(...args);
export const readdir = (...args) => fsProxy.readdir(...args);
export const stat = (...args) => fsProxy.stat(...args);
export const lstat = (...args) => fsProxy.lstat(...args);
export const access = (...args) => fsProxy.access(...args);
export const rename = (...args) => fsProxy.rename(...args);
export const rmdir = (...args) => fsProxy.rmdir(...args);
export const copyFile = (...args) => fsProxy.copyFile(...args);
export const realpath = (...args) => fsProxy.realpath(...args);
export const chmod = (...args) => fsProxy.chmod(...args);
export const chown = (...args) => fsProxy.chown(...args);
export const utimes = (...args) => fsProxy.utimes(...args);
export const fsync = (...args) => fsProxy.fsync(...args);
export const open = (...args) => fsProxy.open(...args);
export const close = (...args) => fsProxy.close(...args);
export const read = (...args) => fsProxy.read(...args);
export const write = (...args) => fsProxy.write(...args);
export const promises = fsProxy.promises;
export const createReadStream = (...args) => fsProxy.createReadStream(...args);
export const createWriteStream = (...args) => fsProxy.createWriteStream(...args);
export const watch = (...args) => fsProxy.watch(...args);
export const watchFile = (...args) => fsProxy.watchFile(...args);
export const unwatchFile = (...args) => fsProxy.unwatchFile(...args);
export const exists = (...args) => fsProxy.exists(...args);
export const mkdir = (...args) => fsProxy.mkdir(...args);
export const unlink = (...args) => fsProxy.unlink(...args);
export const fstat = (...args) => fsProxy.fstat(...args);
export const ftruncate = (...args) => fsProxy.ftruncate(...args);
export const fsyncSync = (...args) => fsProxy.fsyncSync(...args);
export const fdatasync = (...args) => fsProxy.fdatasync(...args);
export const fdatasyncSync = (...args) => fsProxy.fdatasyncSync(...args);
export const statSync = (...args) => fsProxy.statSync(...args);
export const lstatSync = (...args) => fsProxy.lstatSync(...args);
export const realpathSync = (...args) => fsProxy.realpathSync(...args);
export const accessSync = (...args) => fsProxy.accessSync(...args);
export const renameSync = (...args) => fsProxy.renameSync(...args);
export const rmdirSync = (...args) => fsProxy.rmdirSync(...args);
export const copyFileSync = (...args) => fsProxy.copyFileSync(...args);
export const chmodSync = (...args) => fsProxy.chmodSync(...args);
export const chownSync = (...args) => fsProxy.chownSync(...args);
export const utimesSync = (...args) => fsProxy.utimesSync(...args);
export const fstatSync = (...args) => fsProxy.fstatSync(...args);
export const truncateSync = (...args) => fsProxy.truncateSync(...args);
export const ftruncateSync = (...args) => fsProxy.ftruncateSync(...args);
export const readSync = (...args) => fsProxy.readSync(...args);
export const writeSync = (...args) => fsProxy.writeSync(...args);
export const readdirSync = (...args) => fsProxy.readdirSync(...args);
export const link = (...args) => fsProxy.link(...args);
export const linkSync = (...args) => fsProxy.linkSync(...args);
export const symlink = (...args) => fsProxy.symlink(...args);
export const symlinkSync = (...args) => fsProxy.symlinkSync(...args);

export default fsProxy;

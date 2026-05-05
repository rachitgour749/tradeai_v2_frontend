const stream = window.require('stream');
export const { 
  Readable, Writable, Duplex, Transform, PassThrough, 
  finished, pipeline, addAbortSignal 
} = stream;
export default stream;

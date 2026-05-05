import React from 'react';

const Image = ({ src, alt, ...props }) => {
  // Simple img tag replacement for next/image
  return <img src={src} alt={alt} {...props} />;
};

export default Image;


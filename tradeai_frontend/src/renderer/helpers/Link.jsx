import { Link as RouterLink } from 'react-router-dom';
import React from 'react';

const Link = ({ href, children, ...props }) => {
  // Next.js Link uses 'href', React Router uses 'to'
  return <RouterLink to={href} {...props}>{children}</RouterLink>;
};

export default Link;


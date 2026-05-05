import React from "react";

export const IconButton = ({ className = "", style = {}, children, ...props }) => {
  return (
    <button
      type="button"
      className={`inline-flex items-center justify-center border-none bg-transparent p-0 m-0 cursor-pointer transition-opacity hover:opacity-80 active:opacity-60 ${className}`}
      style={style}
      {...props}
    >
      {children}
    </button>
  );
};


import React, { useState } from "react";
import { IconSearch } from "@tabler/icons-react";

const FilterSearch = ({ data, fieldToFilter, onFilterChange }) => {
  const [filterValue, setFilterValue] = useState("");

  const handleFilterChange = (event) => {
    
    const inputValue = event.target.value;
    setFilterValue(inputValue);

    let filteredData = null;
    if (data instanceof Array) {
      // If data is an array,
      

      filteredData = data.filter((item) =>{
        // ]),
        // item[fieldToFilter.toLowerCase()].includes(inputValue.toLowerCase())
        const fieldData = item[fieldToFilter].toString().toLowerCase();
        
        return fieldData && fieldData.includes(inputValue.toLowerCase());
    });

      // filteredData = data.filter((item) => {
      //   const fieldData = item[fieldToFilter.toLowerCase()]; // Get the field data
      //   return (
      //     fieldData &&
      //     fieldData.toLowerCase().includes(inputValue.toLowerCase())
      //   );
      // });
    } else if (typeof data === "object") {
      // If data is an object, filter the object keys based on the filter condition
      
      const filteredKeys = Object.keys(data).filter((key) =>
        key.toLowerCase().includes(inputValue.toLowerCase())
      );
      filteredData = {};
      filteredKeys.forEach((key) => {
        filteredData[key] = data[key];
      });
    }

    //callback function where ever this component is used
    onFilterChange(filteredData);
  };
  return (
    <div className="relative w-full">
      <input
        value={filterValue}
        placeholder={`Search by ${fieldToFilter}`}
        type="search"
        className="border-radius-8 h-8 w-full border border-gray-400 pr-9 pl-3 text-sm outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20"
        onChange={handleFilterChange}
      />
      <span className="pointer-events-none absolute right-2 top-1/2 -translate-y-1/2 text-slate-500">
        <IconSearch size={16} />
      </span>
    </div>
  );
};

export default FilterSearch;


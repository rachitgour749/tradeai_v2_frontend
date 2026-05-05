import React, { useState, useEffect, useRef } from "react";
import useFetchOptions from "../../hooks/useFetchOption";
import { useDebounce } from "../../hooks/useDebounce";
import { ChevronDown, Search, Loader2 } from "lucide-react";

export default function SymbolSearchOwn({
  value,
  onChange,
  placeholder = "Search Symbol",
  exchangeType = "D",
  groupBySymbolName = true,
}) {
  const [searchValue, setSearchValue] = useState("");
  const [isOpen, setIsOpen] = useState(false);
  const containerRef = useRef(null);
  const inputRef = useRef(null);

  const debouncedSearchTerm = useDebounce(searchValue, 500);
  const { optionData, loading, fetchOptions, setOptionData } = useFetchOptions(
    exchangeType,
    groupBySymbolName
  );

  // Sync internal search value with selected value label if it exists
  useEffect(() => {
    if (value && value.label) {
      setSearchValue(value.label);
    } else {
      setSearchValue("");
    }
  }, [value]);

  useEffect(() => {
    if (debouncedSearchTerm?.trim() && debouncedSearchTerm.length >= 2) {
      fetchOptions(debouncedSearchTerm);
    }
  }, [debouncedSearchTerm, fetchOptions]);

  // Click outside to close
  useEffect(() => {
    const handleClickOutside = (event) => {
      if (containerRef.current && !containerRef.current.contains(event.target)) {
        setIsOpen(false);
      }
    };
    document.addEventListener("mousedown", handleClickOutside);
    return () => document.removeEventListener("mousedown", handleClickOutside);
  }, []);

  const handleSelect = (option) => {
    onChange(option);
    setSearchValue(option.label);
    setIsOpen(false);
  };

  const clearInput = () => {
    setSearchValue("");
    setOptionData([]);
    setIsOpen(true);
    inputRef.current?.focus();
  };

  return (
    <div className="relative w-full" ref={containerRef}>
      <div
        className="relative flex items-center bg-white border border-[#cccccc] rounded-[4px] transition-all focus-within:border-wealth-500 focus-within:ring-0"
        style={{ height: "32px", boxSizing: "border-box" }}
      >
        <input
          ref={inputRef}
          type="text"
          className="w-full h-full bg-transparent border-none outline-none px-2 text-[14px] text-slate-700 placeholder:text-slate-400"
          placeholder={placeholder}
          value={searchValue}
          onChange={(e) => {
            setSearchValue(e.target.value);
            setIsOpen(true);
          }}
          onFocus={() => setIsOpen(true)}
          style={{ height: "30px" }}
        />

        <div className="pr-1 flex items-center gap-1">
          {loading && <Loader2 size={12} className="animate-spin text-slate-400" />}
          <div className="w-[1px] h-[20px] bg-slate-200 mx-0.5" />
          <button
            type="button"
            className="px-1 text-slate-400 hover:text-slate-600 transition-colors"
            onClick={() => setIsOpen(!isOpen)}
          >
            <ChevronDown size={16} className={`transition-transform duration-200 ${isOpen ? 'rotate-180' : ''}`} />
          </button>
        </div>
      </div>

      {isOpen && (optionData.length > 0 || loading) && (
        <div className="absolute z-[9999] top-full mt-1 w-full bg-white border border-[#cbd5e1] rounded-[6px] shadow-xl overflow-hidden max-h-[250px] overflow-y-auto">
          {loading && optionData.length === 0 ? (
            <div className="p-3 text-center text-[13px] text-slate-500 italic">
              Searching symbols...
            </div>
          ) : (
            <div className="py-1">
              {optionData.map((option, idx) => (
                <div
                  key={`${option.value}-${idx}`}
                  className="px-3 py-2 flex items-center justify-between cursor-pointer hover:bg-slate-50 transition-colors group"
                  onClick={() => handleSelect(option)}
                >
                  <div className="flex flex-col">
                    <span className="text-[14px] font-medium text-slate-700 group-hover:text-wealth-600 transition-colors truncate max-w-[200px]">
                      {option.label}
                    </span>
                    {option.data?.Exch && (
                      <span className="text-[10px] uppercase font-bold text-slate-400 tracking-tight">
                        {option.data.Exch}
                      </span>
                    )}
                  </div>

                  {value && value.value === option.value && (
                    <div className="w-1.5 h-1.5 rounded-full bg-wealth-500" />
                  )}
                </div>
              ))}
            </div>
          )}
        </div>
      )}

      {isOpen && !loading && searchValue.length >= 2 && optionData.length === 0 && (
        <div className="absolute z-[9999] top-full mt-1 w-full bg-white border border-[#cbd5e1] rounded-[6px] shadow-lg p-3 text-center text-[13px] text-slate-500">
          No matches found
        </div>
      )}
    </div>
  );
}


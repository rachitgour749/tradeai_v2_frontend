import React, { useEffect, useState } from "react";
import Select from "react-select";
import CustomMenuList from "../component/dashboard/watchlist/order/orderComponents/helpers/CustomMenuListSelect";
import CustomOption from "../component/dashboard/watchlist/order/orderComponents/helpers/customOptionReactSelect";
import useFetchOptions from "../component/hooks/useFetchOption";
import { useDebounce } from "../component/hooks/useDebounce";

export default function CustomSelect({
  value,
  onChange,
  placeholder = "Select Symbol",
  customStyles = {},
  exchangeType,
  components = {},
  isMulti = false,
  groupBySymbolName = false,
  maxMenuHeight = 150,
}) {
  const [isClient, setIsClient] = useState(false);
  const [searchValue, setSearchValue] = useState("");
  const debouncedSearchTerm = useDebounce(searchValue, 800);
  const { optionData, setOptionData, loading, fetchOptions } = useFetchOptions(
    exchangeType,
    groupBySymbolName
  );

  const handleInputChange = (inputValue) => {
    setSearchValue(inputValue);
  };

  useEffect(() => {
    if (debouncedSearchTerm?.trim()) {
      fetchOptions(debouncedSearchTerm);
    }
  }, [debouncedSearchTerm]);

  useEffect(() => {
    setIsClient(true);
    return () => {
      setOptionData([]);
    };
  }, []);

  const internalStyles = {
    control: (provided) => ({
      ...provided,
      minHeight: 32,
      height: 32,
      fontSize: 14,
      borderColor: "black",
      ...(customStyles.control ? customStyles.control(provided) : {}),
    }),
    valueContainer: (provided) => ({
      ...provided,
      height: 30,
      padding: '0 6px',
      ...(customStyles.valueContainer ? customStyles.valueContainer(provided) : {}),
    }),
    input: (provided) => ({
      ...provided,
      margin: '0px',
      ...(customStyles.input ? customStyles.input(provided) : {}),
    }),
    indicatorSeparator: (state) => ({
      display: 'none',
    }),
    indicatorsContainer: (provided) => ({
      ...provided,
      height: 30,
      ...(customStyles.indicatorsContainer ? customStyles.indicatorsContainer(provided) : {}),
    }),
    menu: (provided) => ({
      ...provided,
      zIndex: 9999,
      ...(customStyles.menu ? customStyles.menu(provided) : {}),
    }),
    menuPortal: (provided) => ({
      ...provided,
      zIndex: 9999,
      ...(customStyles.menuPortal ? customStyles.menuPortal(provided) : {}),
    }),
    option: (provided) => ({
      ...provided,
      fontSize: 14,
      backgroundColor: "#fff",
      color: "black",
      ...(customStyles.option ? customStyles.option(provided) : {}),
    }),
  };

  return (
    <Select
      isMulti={isMulti}
      value={value}
      onChange={onChange}
      options={optionData}
      components={{
        Option: CustomOption,
        MenuList: CustomMenuList,
        ...components,
      }}
      styles={internalStyles}
      isSearchable={true}
      maxMenuHeight={maxMenuHeight}
      placeholder={placeholder}
      onInputChange={handleInputChange}
      isLoading={loading}
      noOptionsMessage={() => "No Options"}
      menuPortalTarget={isClient ? typeof document !== "undefined" ? document.body : null : null}
    />
  );
}


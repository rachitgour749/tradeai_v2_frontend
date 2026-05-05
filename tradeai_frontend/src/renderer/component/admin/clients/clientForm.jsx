import React, { useState } from "react";
import FullPageLoader from "../../common/FullPageLoader";
import { Eye, EyeOff, ChevronDown, ChevronUp } from "lucide-react";

const InputField = ({ elem, formState, handleInputChange, showPassword, setShowPassword }) => {
  const isMandatory = elem.isMandatory !== false;
  const isPassword = elem.field === "password" || elem.label?.toLowerCase().includes("password");

  return (
    <div className="group flex w-full items-center justify-between py-2 transition-all">
      <label className="w-[180px] text-[13px] font-bold tracking-wide text-slate-700">
        {elem.label}
        {isMandatory && <span className="ml-1 text-red-500">*</span>}
      </label>
      
      <div className="relative flex flex-1">
        <input
          type={isPassword ? (showPassword ? "text" : "password") : elem.value || "text"}
          value={formState[elem.field] || ""}
          placeholder={elem.placeHolder}
          onChange={(e) => handleInputChange(elem.field, e)}
          className="w-full rounded-[6px] border border-slate-400 bg-white px-4 py-1.5 text-[13px] font-medium text-slate-800 outline-none transition-all placeholder:text-slate-400 focus:border-wealth-800 focus:bg-white focus:ring-4 focus:ring-wealth-800/5 group-hover:border-slate-300"
        />
        {isPassword && (
          <button
            type="button"
            onClick={() => setShowPassword(!showPassword)}
            className="absolute right-3 top-1/2 -translate-y-1/2 text-slate-400 hover:text-slate-600"
          >
            {showPassword ? <EyeOff size={18} /> : <Eye size={18} />}
          </button>
        )}
      </div>
    </div>
  );
};

export default function ClientForm({ handleInputChange, loading, fields, formState, error }) {
  const [showPassword, setShowPassword] = useState(false);
  const [showAdditional, setShowAdditional] = useState(false);

  // Group fields into primary and secondary (additional)
  // Fields from Proxy IP onwards are considered additional
  const primaryFields = fields.slice(0, -4);
  const additionalFields = fields.slice(-4);

  return (
    <div className="max-w-[500px] px-8 py-6">
      <FullPageLoader show={loading} />
      
      <div className="space-y-1">
        {primaryFields.map((elem, index) => (
          <InputField 
            key={index} 
            elem={elem} 
            formState={formState}
            handleInputChange={handleInputChange}
            showPassword={showPassword}
            setShowPassword={setShowPassword}
          />
        ))}

        {/* Accordion for Additional Info */}
        <div className="mt-4 border-t border-slate-100 pt-2">
          <button
            type="button"
            onClick={() => setShowAdditional(!showAdditional)}
            className="flex w-full items-center justify-between py-2.5 text-sm font-bold text-slate-800 underline underline-offset-4 hover:text-wealth-800"
          >
            <span>Additional Information</span>
            {showAdditional ? <ChevronUp size={18} /> : <ChevronDown size={18} />}
          </button>
          
          <div className={`mt-2 space-y-1 overflow-hidden transition-all duration-300 ${showAdditional ? "max-h-[500px] pb-4" : "max-h-0"}`}>
            {additionalFields.map((elem, index) => (
              <InputField 
                key={index} 
                elem={elem} 
                formState={formState}
                handleInputChange={handleInputChange}
                showPassword={showPassword}
                setShowPassword={setShowPassword}
              />
            ))}
          </div>
        </div>

        {error && (
          <div className="mt-6 flex items-center gap-2 rounded-xl bg-red-50 p-4 text-red-700 border border-red-100 animate-in fade-in slide-in-from-top-4">
            <div className="h-1.5 w-1.5 shrink-0 rounded-full bg-red-500" />
            <p className="text-xs font-bold leading-tight uppercase tracking-wider">{error}</p>
          </div>
        )}
      </div>
    </div>
  );
}


/**********************************************************************
 * Author: ParshuRam Saini
 * Date: 2025-02-20
 * Description: This page is desinged to configure Settings information.
 * Features:
 * - User can edit or save records limit for future option data
 **********************************************************************/
import React, { useEffect, useState } from "react";
import { toast } from "react-toastify";

import { useGlobalContext } from "../../../context/GlobalContext";
import { warnMessage } from "../../../constant/constant";

function SettingsTemplate() {
  const { recordsLimit, setRecordsLimit } = useGlobalContext();
  const [cloneRecordsLimit, setCloneRecordsLimit] = useState("");

  useEffect(() => {
    setCloneRecordsLimit(recordsLimit);
  }, [recordsLimit]);

  const savehandler = () => {
    if (
      Number(cloneRecordsLimit) < 30
      // || cloneRecordsLimit > 60
    ) {
      toast.warn(warnMessage.records_limit); //
      return;
    }
    toast.success(warnMessage.success_records_limit_message);
    localStorage.setItem("records_limit", cloneRecordsLimit);
    setRecordsLimit(+cloneRecordsLimit);
  };

  return (
    <div className="w-full border rounded-[6px] border-gray-400">
        {/* Header */}
        <div className="px-6 py-4 border-b border-gray-200 bg-gray-100 rounded-t-lg">
          <h4 className="text-xl font-bold text-stone-800 m-0">Settings Configuration</h4>
        </div>

        {/* Body */}
        <div className="px-6 py-10">
          <div className="flex flex-row items-center justify-center gap-4">
            <span className="font-semibold text-stone-800 text-base min-w-[130px]">
              Records Limit:
            </span>
            <input
              className="w-[80px] px-3 py-2 border border-stone-300 rounded-[8px] outline-none focus:border-teal-700 focus:ring-2 focus:ring-teal-700/20 text-stone-800 font-medium transition-all"
              name="records_limit"
              placeholder="60"
              value={cloneRecordsLimit || ""}
              onChange={(e) => {
                let value = e.target.value;
                setCloneRecordsLimit(value);
              }}
              type="number"
            />
          </div>
        </div>

        {/* Footer */}
        <div className="px-6 py-4 border-t border-stone-200 bg-gray-100 rounded-b-lg flex justify-end">
          <button
            className="bg-wealth-800 hover:bg-wealth-900 text-white font-medium py-1.5 px-6 rounded-[8px] transition-colors text-sm"
            type="button"
            id="btn"
            onClick={savehandler}
          >
            Save Changes
          </button>
        </div>
      
    </div>
  );
}

export default SettingsTemplate;

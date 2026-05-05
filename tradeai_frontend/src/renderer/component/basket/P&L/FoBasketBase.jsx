import React from "react";
import { useGlobalContext } from "../../../context/GlobalContext";
import { statusHandler } from "../../dashboard/dashboardTables/helpers";
import {
  delBasket,
  getFOBasketID,
} from "@services/transactions/transactions.service";
import { AgGridReact } from "ag-grid-react";
import { Row, Col } from "@nextui-org/react";
import { useRouter } from "next/router";
import { toast } from "react-toastify";

import { IconEye, IconTrash } from "@tabler/icons-react";
const rowHeight = 35;
const headerHeight = 35;

function FoBasketBase() {
  const { fnoBasketRowData, setFnoBasketRowData } = useGlobalContext();
  const router = useRouter();

  const handleBasket = async (param) => {
    try {
      const res = await getFOBasketID(param?.id);
      router.push({
        pathname: "/EditBasketOpton",
        query: { data: JSON.stringify(res) },
      });
    } catch (error) {
      console.error(error);
    }
  };

  const handleDelBasket = async (param) => {
    try {
      const res = await delBasket(param.name);
      setFnoBasketRowData((prev) =>
        prev.filter((item) => item.id !== param?.id)
      );
      toast.success("deleted !!");
    } catch (error) {
      console.log("error delete F&O basket", error);
    }
  };

  const renderActionCell = (param) => (
    <div style={{ display: "flex", alignItems: "center", justifyContent: "center", gap: "10px", width: "100%" }}>
      <div className="action-icon-btn">
        <IconEye
          size={18}
          strokeWidth={2}
          color={"#334155"}
          onClick={() => {
            if (param.data.status === "draft") {
              handleBasket(param.data);
            }
          }}
          style={{
            cursor: "pointer",
            visibility: param.data.status === "running" ? "hidden" : "visible",
          }}
          title="View/Edit Basket"
        />
      </div>
      <div className="action-icon-btn">
        <IconTrash
          size={18}
          strokeWidth={2}
          color={"#ef4444"}
          onClick={() => handleDelBasket(param.data)}
          style={{ cursor: "pointer" }}
          title="Delete Basket"
        />
      </div>
    </div>
  );

  const defaultColDef = {
    resizable: true,
    sortable: true,
    filter: true,
    flex: 1,
    cellStyle: {
      display: "flex",
      alignItems: "center",
      justifyContent: "center",
    },
  };

  return (
    <div className="ag-theme-balham basket1-table" style={{ height: "55vh", marginTop: "10px" }}>
      <AgGridReact
        headerHeight={headerHeight}
        rowHeight={rowHeight}
        rowData={fnoBasketRowData}
        defaultColDef={defaultColDef}
        columnDefs={[
          {
            field: "id",
            headerName: "ID",
            width: 60,
            flex: 0.2,
            suppressMenu: true,
          },
          {
            field: "name",
            headerName: "BASKET NAME",
            flex: 1.2,
          },
          {
            field: "type",
            headerName: "BASKET TYPE",
            cellRenderer: (param) => (
              <span className="basket-type-badge">
                {statusHandler(param)}
              </span>
            ),
            flex: 1,
          },
          {
            headerName: "ACTION",
            field: "action",
            width: 130,
            flex: 0.6,
            suppressMenu: true,
            cellRenderer: renderActionCell,
          },
        ]}
      ></AgGridReact>
    </div>
  );
}

export default FoBasketBase;


import React, { useEffect, useState, useRef, memo, useCallback } from "react";
import SiderLeft from "../component/dashboard/siderLeft";
import SiderRight from "../component/dashboard/siderRight";
import { getTabledata } from "../APIS/TTapis";
import MainView from "../component/mainView/mainView";
import RiskModal from "../component/auth/login/Modal";
import { useGlobalContext } from "../context/GlobalContext";
import TopRightNavigationButton from "../component/common/TopRightNavigationButton";
import IndicesIndicator from "./_IndicesIndicator";
function Dashboard(props) {
  const [showModal, setShowModal] = useState(false); // showing risk modal
  const [showtable, setshowtable] = useState("orderbook"); //to show type of orderbook
  const [tableColumns, setTableColumns] = useState(props.defaultColumns); // setting columns for the table
  const [collapsed, setCollapsed] = useState(false);
  const [collapsed1, setCollapsed1] = useState(false);
  const {
    cl,
    refreshTokenTable,
    liveDataProcess,
    liveDataProcessIIFLSMC,
    currentSocketBroker,
    setshares,
    flowLtpShares,
    clientIds,
    subscribeExchangeFlag,
    getAllClientItem,
  } = useGlobalContext();

  ///--- for already login client status green circle -----///
  // Redundant: Already handled by GlobalContext on app start
  // useEffect(() => {
  //   getAllClientItem();
  // }, []);

  const tableBody = useCallback(
    () => useRef(props.defaultRows),
    [props.defaultRows]
  ); // to store data in table body

  //cl contains selected client
  //fixClient is a reduce function which sets the client name

  //ltp data of all the symbols

  // to filter the table on client click
  const [filteredbody, setFilteredbody] = useState([]); //
  const [cloneFilteredbody, setCloneFilteredbody] = useState([]); //
  const [isDataLoading, setIsDataLoading] = useState(false);

  useEffect(() => {
    const hasVisited = sessionStorage.getItem("hasVisited");
    // if (!hasVisited) {
    if (currentSocketBroker === "MOSWAL") {
      liveDataProcess?.on("message", (msg) => {
        if (msg.type == "LTP" && flowLtpShares.current) {
          setshares(msg.data);
        }
      });
    } else if (
      currentSocketBroker === "IIFL" ||
      currentSocketBroker === "SMC"
    ) {
      liveDataProcessIIFLSMC?.on("message", (msg) => {
        if (msg.type == "LTP" && flowLtpShares.current) {
          setshares(msg.data);
        }
      });
    }
    if (!hasVisited) {
      setShowModal(true);
      // subscribeExchangeFlag(false);
    } else {
    }
  }, [currentSocketBroker, subscribeExchangeFlag]);

  // filteredbody ************************************************************>
  const filterAccounts = (clt) => {
    if (clt.length == 0) {
      //return all the records of table if no client is selected
      return tableBody.current;
    } else if (clt.length > 0) {
      //return records corresponding to the client
      const temp = tableBody.current?.filter((row) => {
        const result = clt.some((client) => {
          if (!client) {
            return false;
          }
          return row.ClientID.toLowerCase().includes(client.toLowerCase());
        });
        return result;
      });

      /// commented the sort logic based on cliend id
      return temp;
      //sorting the clients in ascending order
      // return temp?.sort((a, b) => {
      //   const fa = a.ClientID.toLowerCase();
      //   const fb = b.ClientID.toLowerCase();
      //   if (fa < fb) {
      //     return -1;
      //   }
      //   if (fa > fb) {
      //     return 1;
      //   }
      //   return 0;
      // });
    } else {
      return "There doesn't seem to be an account associated with this profile. Please add an account to continue.";
    }
  };

  //effect when some client is seleted to filter the table w.r.t client
  useEffect(() => {
    const selectedItems = filterAccounts(cl);
    setFilteredbody(selectedItems);
    setCloneFilteredbody(selectedItems);
  }, [cl]);

  //effect when some other table is selected
  //it will show filtered data even , table is changed
  useEffect(() => {
    const change = async () => {
      setIsDataLoading(true);
      if (
        [
          "orderbook",
          "tradebook",
          "netpositions",
          "margin",
          "holdings",
        ].includes(showtable)
      ) {
        const [cols, tblBody] = await getTabledata(showtable, clientIds);
        setTableColumns(cols);
        tableBody.current = tblBody;
        const filtTbl = filterAccounts(cl);
        setFilteredbody(filtTbl);
        setCloneFilteredbody(filtTbl);
        setIsDataLoading(false);
      }
    };
    change();
  }, [showtable, refreshTokenTable]);

  return (
    <IndicesIndicator>
      <div className="flex overflow-hidden">
        <div className="relative flex w-full flex-nowrap justify-between overflow-hidden">
          <div className="relative z-30">
            <SiderLeft collapsed={collapsed} setCollapsed={setCollapsed} />
          </div>

          {!collapsed && (
            <button
              type="button"
              onClick={() => setCollapsed(true)}
              className="fixed left-0 top-26 z-20 h-[500px] w-5 rounded-r-[8px] bg-teal-800 text-white shadow-md transition hover:bg-teal-900"
              title="Open clients sidebar"
            >
              <span className="mt-10 block -rotate-90 text-sm font-semibold tracking-wide">
                Clients
              </span>
            </button>
          )}

          <div className='w-full'>
            <MainView
              showtable={showtable}
              setshowtable={setshowtable}
              tableColumns={tableColumns}
              filteredbody={filteredbody}
              setFilteredbody={setFilteredbody}
              cloneFilteredbody={cloneFilteredbody}
              setCloneFilteredbody={setCloneFilteredbody}
              isDataLoading={isDataLoading}
            ></MainView>
          </div>

          <div className="relative z-30">
            <SiderRight collapsed={collapsed1} setCollapsed={setCollapsed1} />
          </div>

          {!collapsed1 && (
            <button
              type="button"
              onClick={() => setCollapsed1(true)}
              className="fixed right-0 top-26 z-20 h-[500px] w-5 rounded-l-[8px] bg-teal-800 text-white shadow-md transition hover:bg-teal-900"
              title="Open watchlist sidebar"
            >
              <span className="mt-10 block -rotate-90 text-sm font-semibold tracking-wide">
                Watchlist
              </span>
            </button>
          )}
        </div>
      </div>
      {showModal && <RiskModal toggle={showModal} setToggle={setShowModal} />}

      <div className="absolute bottom-0 flex w-full justify-center" />
    </IndicesIndicator>
  );
}

// Exporting a function called getStaticProps will pre-render a page at build time using the props returned from the function:
/* export const getStaticProps = async () => {
  const [columns, tableBody] = await getTabledata("orderbook");

  return {
    props: {
      defaultColumns: columns,
      defaultRows: tableBody,
    },
  };
}; */

export default memo(Dashboard);


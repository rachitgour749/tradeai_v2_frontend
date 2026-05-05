import { Grid, Row, Container } from "@nextui-org/react";
import SymbolIndicator from "./indicator/symbolIndicator";
import TopRightNavigationButton from "../common/TopRightNavigationButton";

function Indicators() {
  return (
    <>
      <div className="mt-2 w-full flex justify-between">
          <div className="">
            <SymbolIndicator />
          </div>
          <div className="flex">
              <TopRightNavigationButton />
          </div>
     
      </div>
    </>
  );
};

export default Indicators;


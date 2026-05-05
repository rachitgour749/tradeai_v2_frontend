import React, { useMemo, useState } from "react";
import { useRouter } from "next/router";
import {
  CandlestickChart,
  ChevronDown,
  FileSpreadsheet,
  ShoppingBasket,
  Wallet,
} from "lucide-react";

function TopRightNavigationButton() {
  const router = useRouter();
  const [basketMenuOpen, setBasketMenuOpen] = useState(false);

  const currentRoute = router.pathname;

  const activeTab = useMemo(() => {
    switch (currentRoute) {
      case "/cash&equity":
        return "/cash&equity";
      case "/options":
        return "/options";
      case "/trade-excel":
        return "/trade-excel";
      case "/basket":
        return "/basket";
    }
  }, [currentRoute]);

  const handleFOBasket = () => {
    router.push("/FOBasket");
  };

  const handleRouterBasket = (e) => {
    e.preventDefault();
    router.push("/basket");
  };

  const baseButtonClass =
    "inline-flex h-9 items-center justify-center gap-2 rounded-[5px] border px-3 text-sm font-medium transition-colors";

  const getButtonClass = (isActive) =>
    `${baseButtonClass} ${
      isActive
        ? "border-wealth-900 bg-wealth-900 text-[#cca87f]"
        : "border-wealth-800 bg-white text-wealth-900 hover:bg-wealth-800/10"
    }`;

  return (
    <div className="flex flex-row items-center gap-2 p-2">
        <button
          type="button"
          title="Equity"
          className={getButtonClass(activeTab === "/cash&equity")}
          onClick={() => {
            router.push("/cash&equity");
          }}
        >
          <Wallet size={18} />
          <span>Equity</span>
        </button>

        <button
          type="button"
          title="F&O"
          className={getButtonClass(activeTab === "/options")}
          onClick={() => {
            router.push("/options");
          }}
        >
          <CandlestickChart size={18} />
          <span>F&O</span>
        </button>

        <button
          type="button"
          title="Trade Excel"
          className={getButtonClass(activeTab === "/trade-excel")}
          onClick={() => {
            router.push("/trade-excel");
          }}
        >
          <FileSpreadsheet size={18} />
          <span>Trade Excel</span>
        </button>

        <div className="relative">
          <button
            type="button"
            title="Basket"
            onClick={() => setBasketMenuOpen((prev) => !prev)}
            className={getButtonClass(activeTab === "/basket")}
          >
            <ShoppingBasket size={18} />
            <span>Basket</span>
            <ChevronDown size={16} className="opacity-80" />
          </button>

          {basketMenuOpen && (
            <div className="absolute right-0 z-50 mt-2 min-w-[13rem] overflow-hidden rounded-lg border border-stone-200 bg-white py-1 shadow-lg">
              <button
                type="button"
                className="block w-full px-3 py-2 text-left text-sm text-stone-700 transition-colors hover:bg-wealth-50"
                onClick={() => {
                  setBasketMenuOpen(false);
                  handleFOBasket();
                }}
              >
                F&O Basket
              </button>
              <button
                type="button"
                className="block w-full px-3 py-2 text-left text-sm text-stone-700 transition-colors hover:bg-wealth-50"
                onClick={(e) => {
                  setBasketMenuOpen(false);
                  handleRouterBasket(e);
                }}
              >
                Equity Basket
              </button>
            </div>
          )}
        </div>
    </div>
  );
}

export default TopRightNavigationButton;


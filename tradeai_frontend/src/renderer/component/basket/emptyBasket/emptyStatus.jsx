import { useRouter } from "next/router";

const EmptyStatus = (props) => {
  const router = useRouter();

  const handlerClickFOBasket = () => {
    router.push("/BasketOptions");
  };

  const handleWebHook = () => {
    router.push("/Webhook");
  };

  return (
    <>
      <section className="h-[70vh] w-full rounded-xl border border-slate-200 bg-white p-6">
        <div className="mt-20 flex justify-center">
          <img src="../images/basket-fill.png" width={100} alt="basket" />
        </div>
        <div className="mb-10 mt-3 flex justify-center">
          <h4 className="w-max text-lg font-semibold text-slate-500">
            You have not created any basket
          </h4>
        </div>
        <div className="flex justify-center gap-4">
          <button
            type="button"
            className="primary-button border-radius-8 w-40 px-4 py-2 text-sm font-medium"
            onClick={props.addToggle}
          >
            + Equity Basket
          </button>

          <button
            type="button"
            className="primary-button border-radius-8 w-40 px-4 py-2 text-sm font-medium"
            onClick={handlerClickFOBasket}
          >
            + F&O Basket
          </button>
        </div>
      </section>
    </>
  );
};

export default EmptyStatus;


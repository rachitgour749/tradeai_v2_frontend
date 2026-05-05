import { useRouter } from "next/router";
import { useState, useEffect } from "react";
export default function ExitModal(props) {
  const router = useRouter();
  const [message, setMessage] = useState("");
  const handleClose = () => {
    props.setToggle(false);
    props.setCurrentState("list");
    window.scrollTo({ top: 0, behavior: "smooth" });
  };

  useEffect(() => {
    if (props.basketType === "draft") {
      setMessage("Your Order is saved in draft , please check dashboard");
    } else {
      setMessage("Your Order is placed , please check dashboard");
    }
  }, [props]);

  if (!props.toggle) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/35 px-4 backdrop-blur-sm">
      <div className="w-full max-w-md rounded-xl border border-slate-200 bg-white p-5 shadow-xl">
        <div className="flex justify-center">
          <img src="../images/greentick.svg" width={40} alt="success" />
        </div>
        <p className="mt-3 text-center text-sm text-slate-700">{message}</p>
        <div className="mt-5 flex justify-center">
          <button
            type="button"
            className="rounded-md bg-teal-700 px-4 py-2 text-sm font-medium text-white hover:bg-teal-800"
            onClick={handleClose}
          >
            OK
          </button>
        </div>
      </div>
    </div>
  );
}


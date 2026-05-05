const EmptySymbolCard = ({ buySell }) => {
  const Colorgrid = buySell ? "#E9FFDB" : "#FDEEEF";
  return (
    <section
      className="mt-6 flex h-[6.5rem] w-56 shrink-0 flex-col items-center justify-center rounded-lg border border-slate-200 shadow-sm"
      style={{ backgroundColor: Colorgrid }}
    >
      <h3 className="mt-10 text-center text-lg font-semibold leading-tight text-slate-800">
        No Symbol
      </h3>
    </section>
  );
};

export default EmptySymbolCard;


import TerminalWindow from "../dashboard/terminal/terminal";

const CmdCli = (props) => {
  return (
    <>
      {/* <Card
        css={{
          "@sm": { maxWidth: "550px" },
          "@lg": { maxWidth: "calc(95%)" },
          "@xl": { maxWidth: "calc(75%)" },
          minWidth: "100%",
          minHeight: "550px",
          overflowY: "hidden",
          background: "#000",
        }}
        //   previously 700
      >
        <Card.Body>
          {" "}
        </Card.Body>
      </Card> */}

      {props?.showCmdCli && (
        <div
          className="fixed inset-0 z-[9999] bg-black p-0 m-0"
          role="dialog"
          aria-modal="true"
          aria-label="CLI Terminal"
        >
          <TerminalWindow></TerminalWindow>
        </div>
      )}
    </>
  );
};

export default CmdCli;


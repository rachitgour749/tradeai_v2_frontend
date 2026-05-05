import { Container, Loading, Text } from "@nextui-org/react";
import AuthBase from "../component/auth/authBase";
import { useGlobalContext } from "../context/GlobalContext";
import { lazy, useEffect } from "react";
const LazyComponent = lazy(() => import("../component/auth/authBase"));

function Home() {
  const { setAdminComponent } = useGlobalContext();
  useEffect(() => {
    setAdminComponent("clients");
  }, []);
  return (
    <>      
      <AuthBase />
    </>
  );
}

export default Home;


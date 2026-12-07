
import { RouterProvider } from "react-router-dom";
import { AppProvidersMB } from "./providers";
import { routerMB } from "./router";

export default function AppMB() {
  return (
    <AppProvidersMB>
      <RouterProvider router={routerMB} />
    </AppProvidersMB>
  );
}

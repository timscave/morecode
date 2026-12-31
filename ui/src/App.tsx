import type { ComponentProps } from "react";
import { RouterProvider } from "react-router/dom";
import type { Api } from "./api/client";
import { ApiProvider } from "./api/context";
import { AskReleaseProvider } from "./shell/dockerUpdates";
import { ErrorBoundary } from "./shell/ErrorBoundary";
import type { AskRelease } from "./shell/release";
import { ThemeProvider } from "./theme/ThemeProvider";

type Router = ComponentProps<typeof RouterProvider>["router"];

export function App({
  api,
  router,
  askRelease,
}: {
  api: Api;
  router: Router;
  /** How to ask for the latest release. Without it the page never goes online for one. */
  askRelease?: AskRelease | undefined;
}) {
  const routed = <RouterProvider router={router} />;
  return (
    <ErrorBoundary>
      <ApiProvider api={api}>
        <ThemeProvider>
          {askRelease ? (
            <AskReleaseProvider value={askRelease}>{routed}</AskReleaseProvider>
          ) : (
            routed
          )}
        </ThemeProvider>
      </ApiProvider>
    </ErrorBoundary>
  );
}

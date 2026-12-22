
import type { HTMLAttributes, ReactNode } from "react";

import { cnMB } from "../../lib/cn";

type PageContainerPropsMB =
  HTMLAttributes<HTMLDivElement> & {
    children: ReactNode;
  };

export default function PageContainerMB({
  children,
  className,
  ...props
}: PageContainerPropsMB) {
  return (
    <div
      {...props}
      className={cnMB(
        "mx-auto w-full min-w-0 max-w-[1600px] px-4 py-5 sm:px-6 sm:py-6 lg:px-8",
        className,
      )}
    >
      {children}
    </div>
  );
}

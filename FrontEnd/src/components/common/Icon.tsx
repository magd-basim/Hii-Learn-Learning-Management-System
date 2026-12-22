
import {
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  Bell,
  BookOpen,
  CalendarDays,
  Check,
  CheckCircle,
  ChevronLeft,
  ChevronRight,
  ExternalLink,
  Inbox,
  Info,
  Menu,
  Plus,
  Search,
  Settings,
  Users,
  X,
} from "lucide-react";

import type { LucideIcon } from "lucide-react";

type IconNameMB =
  | "menu"
  | "close"
  | "search"
  | "check"
  | "check-circle"
  | "alert-circle"
  | "info"
  | "inbox"
  | "book-open"
  | "users"
  | "calendar"
  | "bell"
  | "plus"
  | "chevron-left"
  | "chevron-right"
  | "arrow-left"
  | "arrow-right"
  | "external-link"
  | "settings";

type IconPropsMB = {
  name: IconNameMB;
  size?: number;
  className?: string;
  strokeWidth?: number;
};

const iconMapMB: Record<IconNameMB, LucideIcon> = {
  menu: Menu,
  close: X,
  search: Search,
  check: Check,
  "check-circle": CheckCircle,
  "alert-circle": AlertCircle,
  info: Info,
  inbox: Inbox,
  "book-open": BookOpen,
  users: Users,
  calendar: CalendarDays,
  bell: Bell,
  plus: Plus,
  "chevron-left": ChevronLeft,
  "chevron-right": ChevronRight,
  "arrow-left": ArrowLeft,
  "arrow-right": ArrowRight,
  "external-link": ExternalLink,
  settings: Settings,
};

export type { IconNameMB };

export default function IconMB({
  name,
  size = 20,
  className,
  strokeWidth = 1.8,
}: IconPropsMB) {
  const IconComponentMB = iconMapMB[name];

  return (
    <IconComponentMB
      size={size}
      strokeWidth={strokeWidth}
      className={className}
      aria-hidden="true"
      focusable="false"
    />
  );
}

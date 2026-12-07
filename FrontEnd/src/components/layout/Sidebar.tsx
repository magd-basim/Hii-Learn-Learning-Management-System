import { NavLink } from "react-router-dom";

export type SidebarLinkMB = {
  label: string;
  path: string;
  permission?: string;
};

type SidebarPropsMB = {
  links: SidebarLinkMB[];
  permissions?: string[];
};

export default function SidebarMB({
  links,
  permissions = [],
}: SidebarPropsMB) {
  return (
    <nav className="shared-sidebar">
      {links
        .filter(
          (link) =>
            !link.permission ||
            permissions.includes(link.permission),
        )
        .map((link) => (
          <NavLink
            key={link.path}
            to={link.path}
            className={({ isActive }) =>
              isActive ? "nav-link active" : "nav-link"
            }
          >
            {link.label}
          </NavLink>
        ))}
    </nav>
  );
}

import { Link, type LinkProps } from "react-router-dom";
import { buttonClasses } from "./Button";

type ButtonVariant = "primary" | "ghost";

interface ButtonLinkProps extends LinkProps {
  variant?: ButtonVariant;
}

export function ButtonLink({ variant = "primary", className, ...props }: ButtonLinkProps) {
  return <Link className={buttonClasses(variant, className)} {...props} />;
}

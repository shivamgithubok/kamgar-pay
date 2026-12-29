"use client";

import { useState } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";

import { Button } from "@/components/ui/button";
import { Input } from "@/components/ui/input";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { useAuth } from "@/contexts/auth-context";
import { ApiError } from "@/lib/api-client";

function toOrgCode(value: string) {
  return value
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "")
    .slice(0, 50);
}

export default function SignupPage() {
  const [organizationName, setOrganizationName] = useState("");
  const [organizationCode, setOrganizationCode] = useState("");
  const [codeEdited, setCodeEdited] = useState(false);
  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);
  const { signUp } = useAuth();
  const router = useRouter();

  const handleSubmit = async (event: React.FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setIsSubmitting(true);
    setErrorMessage(null);

    try {
      await signUp({
        organization_name: organizationName,
        organization_code: organizationCode || toOrgCode(organizationName),
        full_name: fullName,
        email,
        password,
      });
      router.replace("/");
    } catch (error) {
      if (error instanceof ApiError) {
        setErrorMessage(error.message);
      } else {
        setErrorMessage("Unable to create the company right now. Make sure the backend is running on port 8000.");
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  return (
    <div className="relative flex min-h-screen items-center justify-center px-4 py-10">
      <div className="pointer-events-none absolute inset-0 bg-[radial-gradient(circle_at_top_left,_rgba(37,99,235,0.12),_transparent_42%),radial-gradient(circle_at_bottom_right,_rgba(249,115,22,0.1),_transparent_36%)]" />
      <Card className="relative w-full max-w-md overflow-hidden">
        <CardHeader className="border-0 pb-2">
          <div className="mb-3 flex h-11 w-11 items-center justify-center rounded-2xl bg-primary text-sm font-bold text-primary-foreground">
            L
          </div>
          <CardTitle className="text-2xl font-semibold tracking-tight">Create your company</CardTitle>
          <CardDescription>
            Each company has its own workers, payroll, and advances. Other companies cannot see your data.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <form className="space-y-4" onSubmit={handleSubmit}>
            <label className="block space-y-1.5">
              <span className="text-sm font-medium text-labour-ink">Company name</span>
              <Input
                value={organizationName}
                onChange={(event) => {
                  const nextName = event.target.value;
                  setOrganizationName(nextName);
                  if (!codeEdited) {
                    setOrganizationCode(toOrgCode(nextName));
                  }
                }}
                placeholder="Sharma Sites"
                required
              />
            </label>
            <label className="block space-y-1.5">
              <span className="text-sm font-medium text-labour-ink">Company code</span>
              <Input
                value={organizationCode}
                onChange={(event) => {
                  setCodeEdited(true);
                  setOrganizationCode(toOrgCode(event.target.value));
                }}
                placeholder="sharma-sites"
                autoComplete="organization"
                required
              />
              <span className="text-xs text-muted-foreground">Use this code at login. Example: sharma-sites</span>
            </label>
            <label className="block space-y-1.5">
              <span className="text-sm font-medium text-labour-ink">Your name</span>
              <Input value={fullName} onChange={(event) => setFullName(event.target.value)} placeholder="Ravi Sharma" required />
            </label>
            <label className="block space-y-1.5">
              <span className="text-sm font-medium text-labour-ink">Email</span>
              <Input type="email" value={email} onChange={(event) => setEmail(event.target.value)} placeholder="ravi@sharma-sites.com" autoComplete="email" required />
            </label>
            <label className="block space-y-1.5">
              <span className="text-sm font-medium text-labour-ink">Password</span>
              <Input
                type="password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                placeholder="At least 8 characters"
                autoComplete="new-password"
                minLength={8}
                required
              />
            </label>
            {errorMessage ? <p className="rounded-xl border border-red-200 bg-red-50 px-3 py-2 text-sm text-red-700">{errorMessage}</p> : null}
            <Button className="w-full" type="submit" disabled={isSubmitting}>
              {isSubmitting ? "Creating company…" : "Create company"}
            </Button>
          </form>
          <p className="mt-4 text-center text-sm text-muted-foreground">
            Already have a company?{" "}
            <Link className="font-semibold text-foreground underline underline-offset-4" href="/login">
              Sign in
            </Link>
          </p>
        </CardContent>
      </Card>
    </div>
  );
}

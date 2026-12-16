export const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

export const rules = {
  name: (v) => (v.trim().length < 2 ? "Please enter your name." : ""),
  email: (v) => (!v.trim() ? "Enter your email." : !EMAIL_RE.test(v.trim()) ? "Enter a valid email address." : ""),
  loginPassword: (v) => (!v ? "Enter your password." : ""),
  newPassword: (v) =>
    v.length < 10
      ? "Use at least 10 characters."
      : !/[A-Za-z]/.test(v) || !/\d/.test(v)
        ? "Include a letter and a number."
        : "",
};

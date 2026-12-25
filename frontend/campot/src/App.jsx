import { useState } from "react";

function App() {
  const [isSignUp, setIsSignUp] = useState(false);
  const [formData, setFormData] = useState({
    firstName: "",
    lastName: "",
    email: "",
    password: "",
  });

  const handleChange = (e) => {
    setFormData({ ...formData, [e.target.name]: e.target.value });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    console.log(isSignUp ? "Signing up:" : "Signing in:", formData);
  };

  const handleGoogleAuth = () => {
    console.log("Continuing with Google...");
    // Add your Firebase / Supabase / OAuth Google sign-in trigger here
  };

  return (
    <div className="min-h-screen bg-[#0B111E] text-white flex flex-col items-center justify-center px-6 py-12 font-sans">
      <div className="flex flex-col items-center w-full">
        <h1 className="text-4xl text-center font-bold text-blue-600 pt-4">
          CamPot
        </h1>
        <h2 className="text-center font-semibold p-4">
          AI Powered Smart Road Defect Detection and Monitoring System
        </h2>

        {/* Upper Blue Box */}
        <div className="rounded-full border border-blue-100 bg-blue-300 h-16 px-8 flex items-center justify-center">
          <h3 className="font-semibold text-white">
            Detect → Locate → Assign Responsibility → Track → Verify
          </h3>
        </div>

        {/* Arched "Let's Report.." Text */}
        <div className="mt-12 -mb-4 flex justify-center">
          <svg viewBox="0 0 400 110" className="w-80 h-24 overflow-visible">
            <defs>
              <path id="report-arc" d="M 40,95 A 180,150 0 0,1 360,95" />
            </defs>
            <text
              fill="#E2E8F0"
              className="text-2xl font-extrabold tracking-wider"
            >
              <textPath
                href="#report-arc"
                startOffset="50%"
                textAnchor="middle"
              >
                Let's Report..
              </textPath>
            </text>
          </svg>
        </div>
      </div>

      {/* Sign In / Sign Up Card */}
      <div className="w-full max-w-md bg-[#0A0F1A] border border-slate-800/80 rounded-2xl p-8 shadow-2xl">
        <h3 className="text-2xl font-bold text-white mb-2">
          {isSignUp ? "Create an Account" : "Welcome Back"}
        </h3>
        <p className="text-sm text-slate-400 mb-6 leading-relaxed">
          {isSignUp
            ? "Sign up to start reporting and monitoring road infrastructure."
            : "Sign in to access your infrastructure monitoring dashboard."}
        </p>

        <form onSubmit={handleSubmit} className="space-y-4">
          {/* First Name & Last Name */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                First Name
              </label>
              <input
                type="text"
                name="firstName"
                value={formData.firstName}
                onChange={handleChange}
                placeholder="Enter first name"
                required
                className="w-full bg-[#131B2B] text-white placeholder-slate-500 text-sm rounded-lg px-4 py-3 border border-slate-800 focus:outline-none focus:border-blue-500"
              />
            </div>

            <div>
              <label className="block text-xs font-semibold text-slate-300 mb-1.5">
                Last Name
              </label>
              <input
                type="text"
                name="lastName"
                value={formData.lastName}
                onChange={handleChange}
                placeholder="Enter last name"
                required
                className="w-full bg-[#131B2B] text-white placeholder-slate-500 text-sm rounded-lg px-4 py-3 border border-slate-800 focus:outline-none focus:border-blue-500"
              />
            </div>
          </div>

          {/* Email Address */}
          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-1.5">
              Email Address
            </label>
            <input
              type="email"
              name="email"
              value={formData.email}
              onChange={handleChange}
              placeholder="Enter your email"
              required
              className="w-full bg-[#131B2B] text-white placeholder-slate-500 text-sm rounded-lg px-4 py-3 border border-slate-800 focus:outline-none focus:border-blue-500"
            />
          </div>

          {/* Password */}
          <div>
            <label className="block text-xs font-semibold text-slate-300 mb-1.5">
              Password
            </label>
            <input
              type="password"
              name="password"
              value={formData.password}
              onChange={handleChange}
              placeholder="Enter your password"
              required
              className="w-full bg-[#131B2B] text-white placeholder-slate-500 text-sm rounded-lg px-4 py-3 border border-slate-800 focus:outline-none focus:border-blue-500"
            />
          </div>

          {/* Submit Button */}
          <button
            type="submit"
            className="w-full bg-[#2563EB] hover:bg-blue-500 text-white font-semibold py-3 rounded-lg transition-colors mt-2 cursor-pointer"
          >
            {isSignUp ? "Sign Up" : "Sign In"}
          </button>
        </form>

        {/* Divider */}
        <div className="relative my-6 flex items-center justify-center">
          <div className="border-t border-slate-800 w-full"></div>
          <span className="bg-[#0A0F1A] px-3 text-xs font-medium text-slate-500 uppercase">
            or
          </span>
          <div className="border-t border-slate-800 w-full"></div>
        </div>

        {/* Continue with Google Button */}
        <button
          type="button"
          onClick={handleGoogleAuth}
          className="w-full bg-[#131B2B] hover:bg-slate-800 text-white font-semibold py-3 px-4 rounded-lg border border-slate-700/80 flex items-center justify-center gap-3 transition-colors cursor-pointer"
        >
          <svg className="w-5 h-5" viewBox="0 0 24 24">
            <path
              fill="#4285F4"
              d="M23.745 12.27c0-.7-.06-1.4-.19-2.07H12v4.51h6.6c-.29 1.52-1.14 2.82-2.4 3.68v3.05h3.88c2.27-2.09 3.665-5.17 3.665-9.17Z"
            />
            <path
              fill="#34A853"
              d="M12 24c3.24 0 5.95-1.08 7.93-2.91l-3.88-3.05c-1.08.72-2.45 1.16-4.05 1.16-3.12 0-5.77-2.11-6.72-4.96H1.29v3.14C3.26 21.3 7.31 24 12 24Z"
            />
            <path
              fill="#FBBC05"
              d="M5.28 14.24c-.24-.72-.38-1.49-.38-2.24s.14-1.52.38-2.24V6.62H1.29C.47 8.24 0 10.06 0 12s.47 3.76 1.29 5.38l3.99-3.14Z"
            />
            <path
              fill="#EA4335"
              d="M12 4.75c1.77 0 3.35.61 4.6 1.8l3.42-3.42C17.95 1.19 15.24 0 12 0 7.31 0 3.26 2.7 1.29 6.62l3.99 3.14c.95-2.85 3.6-4.96 6.72-4.96Z"
            />
          </svg>
          <span>Continue with Google</span>
        </button>

        {/* Sign In / Sign Up Switcher */}
        <div className="mt-6 text-center text-sm text-slate-400">
          {isSignUp ? "Already have an account?" : "Don't have an account?"}{" "}
          <button
            type="button"
            onClick={() => setIsSignUp(!isSignUp)}
            className="text-blue-500 hover:text-blue-400 font-semibold cursor-pointer"
          >
            {isSignUp ? "Sign In" : "Sign Up"}
          </button>
        </div>
      </div>
    </div>
  );
}

export default App;

function Login() {
  return (
    <div className="min-h-screen bg-slate-950 flex items-center justify-center">
      <div className="bg-slate-900 p-8 rounded-xl w-96">

        <h1 className="text-white text-3xl font-bold text-center mb-6">
          Login
        </h1>

        <input
          type="email"
          placeholder="Email"
          className="w-full p-3 mb-4 rounded"
        />

        <input
          type="password"
          placeholder="Password"
          className="w-full p-3 mb-4 rounded"
        />

        <button className="w-full bg-cyan-500 p-3 rounded text-white">
          Login
        </button>

      </div>
    </div>
  );
}

export default Login;
import { Route, Routes } from "react-router-dom";
import { Layout } from "@/components/layout/Layout";
import Landing from "@/pages/Landing";
import Simulator from "@/pages/Simulator";
import Benchmark from "@/pages/Benchmark";
import NotFound from "@/pages/NotFound";

export default function App() {
  return (
    <Routes>
      <Route element={<Layout />}>
        <Route path="/" element={<Landing />} />
        <Route path="/simulator" element={<Simulator />} />
        <Route path="/benchmark" element={<Benchmark />} />
        <Route path="*" element={<NotFound />} />
      </Route>
    </Routes>
  );
}

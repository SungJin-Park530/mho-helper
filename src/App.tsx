import { HashRouter, Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import CurrencyPage from './pages/CurrencyPage';
import DamagePage from './pages/DamagePage';
import SimulatorPage from './pages/SimulatorPage';

export default function App() {
  return (
    <HashRouter>
      <Routes>
        <Route path="/" element={<Layout />}>
          <Route index element={<Navigate to="/currency" replace />} />
          <Route path="currency" element={<CurrencyPage />} />
          <Route path="damage" element={<DamagePage />} />
          <Route path="simulator" element={<SimulatorPage />} />
        </Route>
      </Routes>
    </HashRouter>
  );
}
import {RouterProvider} from 'react-router-dom';
import {router} from './routes';
import {Toast} from './components/ui/Toast';

export function App() {
  return (
    <>
      <RouterProvider router={router} />
      <Toast />
    </>
  );
}


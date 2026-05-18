import {createBrowserRouter} from 'react-router-dom';
import {ProjectList} from './pages/ProjectList';
import {Workspace} from './pages/Workspace';

export const router = createBrowserRouter([
  {path: '/', element: <ProjectList />},
  {path: '/projects/:pid', element: <Workspace />}
]);


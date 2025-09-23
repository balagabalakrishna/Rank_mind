import React from 'react';
import Threads from './Threads';
import './Threads.css';

function App() {
  return (
    <div style={{ width: '100vw', height: '100vh', position: 'fixed', top: 0, left: 0, zIndex: -1 }}>
      <Threads amplitude={1} distance={0} enableMouseInteraction={true} />
    </div>
  );
}

export default App;

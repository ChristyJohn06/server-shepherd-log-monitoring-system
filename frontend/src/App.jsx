import React from 'react'
import SheepCanvas from './SheepCanvas'

export default function App(){
  return (
    <div style={{padding:20,fontFamily:'sans-serif'}}>
      <h2>Server Shepherd — Gamified Log Monitor</h2>
      <div style={{border:'1px solid #ccc',borderRadius:8,padding:10}}>
        <SheepCanvas />
      </div>
    </div>
  )
}

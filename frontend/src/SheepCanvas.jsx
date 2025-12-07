import React, { useEffect, useRef, useState } from "react";
import Sketch from "react-p5";

export default function SheepCanvas() {
  const [events, setEvents] = useState([]);
  const wsRef = useRef(null);

  useEffect(() => {
    const ws = new WebSocket("ws://localhost:8000/ws");
    ws.onopen = () => console.log("ws open");
    ws.onmessage = (ev) => {
      try {
        const msg = JSON.parse(ev.data);
        if (msg.type === "event") {
          const e = msg.event;
          const color = statusToColor(e.status);
          const sheep = { id: e.id, x: Math.random() * 700 + 50, y: Math.random() * 300 + 50, color, status: e.status, ack: false, short: e.short };
          setEvents(prev => [...prev, sheep]);
        } else if (msg.type === "ack") {
          setEvents(prev => prev.map(s => s.id === msg.event_id ? { ...s, ack: true } : s));
        }
      } catch (err) { console.error(err); }
    };
    wsRef.current = ws;
    return () => ws.close();
  }, []);

  function statusToColor(status) {
    if (status >= 500) return [255, 0, 0];
    if (status >= 400) return [255, 165, 0];
    if (status >= 300) return [0, 120, 200];
    return [50, 200, 100];
  }

  const setup = (p5, canvasParentRef) => {
    p5.createCanvas(800, 450).parent(canvasParentRef);
  };
  const draw = (p5) => {
    p5.background(245);
    p5.fill(20);
    p5.textSize(12);
    p5.text(`Sheep on pasture: ${events.length}`, 10, 15);
    events.forEach((s) => {
      p5.push();
      p5.translate(s.x, s.y);
      if (s.ack) {
        p5.stroke(0);
        p5.strokeWeight(2);
      } else {
        p5.noStroke();
      }
      p5.fill(...s.color);
      p5.ellipse(0, 0, 48, 36);
      p5.fill(230);
      p5.ellipse(-22, 0, 22, 18);
      p5.fill(0);
      p5.ellipse(-24, -3, 3, 3);
      p5.ellipse(-24, 3, 3, 3);
      p5.pop();
    });
  };

  const handleMousePressed = (p5) => {
    const mx = p5.mouseX, my = p5.mouseY;
    const hit = events.find(s => Math.hypot(s.x - mx, s.y - my) < 26);
    if (hit) {
      if (!hit.ack) {
        fetch(`http://localhost:8000/ack/${hit.id}`, { method: "POST" })
          .then(r => r.json()).catch(err => console.error(err));
      } else {
        alert("Already acknowledged:\\n" + hit.short);
      }
    }
  };

  return (
    <div>
      <Sketch setup={setup} draw={draw} mousePressed={(p5) => handleMousePressed(p5)} />
      <div style={{marginTop:10}}>
        <small>Click a sheep to acknowledge (outline appears when acknowledged).</small>
      </div>
    </div>
  );
}

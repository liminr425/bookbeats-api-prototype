import { useEffect, useRef } from "react";
import * as THREE from "three";

// Black space: stars fly toward you and a ring of white slabs turns as you scroll.
export default function Space() {
  const ref = useRef(null);
  useEffect(() => {
    const still = matchMedia("(prefers-reduced-motion: reduce)").matches;
    const renderer = new THREE.WebGLRenderer({ canvas: ref.current, antialias: true });
    renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(45, 1, 0.1, 200);
    camera.position.z = 16;
    const light = new THREE.DirectionalLight("white", 2.5);
    light.position.set(-3, 6, 4);
    scene.add(light, new THREE.AmbientLight("white", 0.15));

    // 90 thin boxes placed around a circle, each twisted a little differently.
    const ring = new THREE.Group();
    const geometry = new THREE.BoxGeometry(2.2, 0.22, 1.1);
    const material = new THREE.MeshStandardMaterial({ color: "#f2f2f2", roughness: 0.5 });
    for (let i = 0; i < 90; i++) {
      const a = (i / 90) * Math.PI * 2;
      const slab = new THREE.Mesh(geometry, material);
      slab.position.set(Math.cos(a) * 6, Math.sin(a) * 6, Math.sin(a * 2) * 0.6);
      slab.rotation.set(Math.sin(a * 3) * 0.5, 0, a);
      ring.add(slab);
    }
    const tilt = new THREE.Group();
    tilt.rotation.x = -1.15;
    tilt.add(ring);
    scene.add(tilt);

    const coords = Array.from({ length: 2400 }, () => (Math.random() - 0.5) * 56);
    const stars = new THREE.Points(
      new THREE.BufferGeometry().setAttribute("position", new THREE.Float32BufferAttribute(coords, 3)),
      new THREE.PointsMaterial({ color: "white", size: 0.07 }),
    );
    scene.add(stars);

    const resize = () => {
      renderer.setSize(innerWidth, innerHeight, false);
      camera.aspect = innerWidth / innerHeight;
      camera.updateProjectionMatrix();
      tilt.scale.setScalar(Math.min(1, camera.aspect));
    };
    addEventListener("resize", resize);
    resize();

    let scroll = scrollY, frame;
    function draw(time) {
      scroll += (scrollY - scroll) * 0.07;
      ring.rotation.z = (still ? 0 : time * 0.00008) + scroll * 0.002;
      tilt.position.y = -3 + Math.min(scroll * 0.006, 5);
      const position = stars.geometry.attributes.position;
      for (let i = 0; i < position.count && !still; i++) {
        const z = position.getZ(i) + 0.05;
        position.setZ(i, z > 16 ? z - 56 : z); // a star past the camera goes back to the far end
      }
      position.needsUpdate = true;
      renderer.render(scene, camera);
      frame = requestAnimationFrame(draw);
    }
    frame = requestAnimationFrame(draw);
    return () => { cancelAnimationFrame(frame); removeEventListener("resize", resize); renderer.dispose(); };
  }, []);

  return <canvas ref={ref} className="stars" aria-hidden="true" />;
}
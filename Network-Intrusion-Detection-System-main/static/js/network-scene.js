(() => {
  if (!window.THREE) return;

  const reducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)",
  ).matches;
  const intrusionCount = window.networkAnalysis?.intrusions || 0;

  function createScene(canvas, compact = false) {
    const host = canvas.parentElement;
    const renderer = new THREE.WebGLRenderer({
      canvas,
      alpha: true,
      antialias: true,
    });
    host.classList.add("webgl-active");
    renderer.setPixelRatio(
      Math.min(window.devicePixelRatio, compact ? 1.5 : 2),
    );
    const scene = new THREE.Scene();
    const camera = new THREE.PerspectiveCamera(compact ? 34 : 38, 1, 0.1, 100);
    camera.position.set(0, compact ? 0.25 : 0.65, compact ? 6.2 : 7.2);
    camera.lookAt(0, 0, 0);

    const nodeMaterial = new THREE.MeshBasicMaterial({ color: 0x2563eb });
    const serverMaterial = new THREE.MeshBasicMaterial({ color: 0x0891b2 });
    const alertMaterial = new THREE.MeshBasicMaterial({ color: 0xd24b4b });
    const lineMaterial = new THREE.LineBasicMaterial({
      color: 0x9ebcf2,
      transparent: true,
      opacity: 0.68,
    });
    const alertLineMaterial = new THREE.LineBasicMaterial({
      color: 0xd98274,
      transparent: true,
      opacity: 0.82,
    });
    const nodePositions = compact
      ? [
          new THREE.Vector3(-2.1, 0, 0),
          new THREE.Vector3(0, 0, 0),
          new THREE.Vector3(2.1, 0, 0),
        ]
      : [
          new THREE.Vector3(0, 1.65, -0.1),
          new THREE.Vector3(0, 0.45, 0),
          new THREE.Vector3(-1.8, -1.25, 0.25),
          new THREE.Vector3(0, -1.25, -0.1),
          new THREE.Vector3(1.8, -1.25, 0.3),
        ];

    function addNode(position, radius, material) {
      const mesh = new THREE.Mesh(
        new THREE.SphereGeometry(radius, 16, 12),
        material,
      );
      mesh.position.copy(position);
      scene.add(mesh);
      const ring = new THREE.Mesh(
        new THREE.RingGeometry(radius * 1.35, radius * 1.45, 24),
        new THREE.MeshBasicMaterial({
          color: material.color,
          transparent: true,
          opacity: 0.24,
          side: THREE.DoubleSide,
        }),
      );
      ring.position.copy(position);
      ring.lookAt(camera.position);
      scene.add(ring);
    }

    if (compact) {
      nodePositions.forEach((position, index) =>
        addNode(
          position,
          0.12,
          index === 1
            ? intrusionCount
              ? alertMaterial
              : nodeMaterial
            : serverMaterial,
        ),
      );
    } else {
      addNode(nodePositions[0], 0.13, nodeMaterial);
      addNode(nodePositions[1], 0.28, nodeMaterial);
      nodePositions
        .slice(2)
        .forEach((position, index) =>
          addNode(
            position,
            0.17,
            index === 2 && intrusionCount ? alertMaterial : serverMaterial,
          ),
        );
    }

    const paths = compact
      ? [
          [nodePositions[0], nodePositions[1]],
          [nodePositions[1], nodePositions[2]],
        ]
      : [
          [nodePositions[0], nodePositions[1]],
          [nodePositions[1], nodePositions[2]],
          [nodePositions[1], nodePositions[3]],
          [nodePositions[1], nodePositions[4]],
        ];
    paths.forEach((path, index) => {
      const geometry = new THREE.BufferGeometry().setFromPoints(path);
      scene.add(
        new THREE.Line(
          geometry,
          !compact && index === 3 && intrusionCount
            ? alertLineMaterial
            : lineMaterial,
        ),
      );
    });

    const packetGroup = new THREE.Group();
    const packetCount = compact ? 3 : 5;
    for (let index = 0; index < packetCount; index += 1) {
      const packet = new THREE.Mesh(
        new THREE.SphereGeometry(compact ? 0.035 : 0.045, 8, 8),
        new THREE.MeshBasicMaterial({
          color:
            index === packetCount - 1 && intrusionCount ? 0xd24b4b : 0x2563eb,
        }),
      );
      packet.userData.progress = index / packetCount;
      packet.userData.pathIndex = index % paths.length;
      packetGroup.add(packet);
    }
    scene.add(packetGroup);

    function resize() {
      const width = host.clientWidth;
      const height = host.clientHeight;
      renderer.setSize(width, height, false);
      camera.aspect = width / height;
      camera.updateProjectionMatrix();
    }

    function animate(time = 0) {
      const seconds = time * 0.001;
      const drift = reducedMotion ? 0 : seconds * 0.18;
      scene.rotation.y = Math.sin(drift) * 0.08;
      scene.rotation.x = Math.cos(drift * 0.7) * 0.025;
      packetGroup.children.forEach((packet) => {
        const path = paths[packet.userData.pathIndex];
        const progress =
          (packet.userData.progress + (reducedMotion ? 0 : seconds * 0.12)) % 1;
        packet.position.lerpVectors(path[0], path[1], progress);
      });
      renderer.render(scene, camera);
      if (!reducedMotion || seconds < 0.1) requestAnimationFrame(animate);
    }

    resize();
    window.addEventListener("resize", resize);
    requestAnimationFrame(animate);
  }

  document
    .querySelectorAll("#network-scene, #dashboard-network-scene")
    .forEach((canvas) => {
      try {
        createScene(canvas, canvas.id === "dashboard-network-scene");
      } catch (_) {
        canvas.style.display = "none";
      }
    });
})();

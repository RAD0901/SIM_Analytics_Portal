import React, { useMemo, useRef, Suspense } from 'react';
import { Canvas, useFrame } from '@react-three/fiber';
import { OrbitControls, Text } from '@react-three/drei';
import * as THREE from 'three';

interface PieSegmentProps {
  startAngle: number;
  endAngle: number;
  color: string;
  glowColor: string;
  radius: number;
  height: number;
  value: number;
  label: string;
  hovered: boolean;
  onClick?: () => void;
  onHover?: (hovered: boolean) => void;
}

interface ChartData {
  label: string;
  value: number;
  color: string;
  glowColor: string;
}

interface Futuristic3DPieChartProps {
  data: ChartData[];
  width?: number;
  height?: number;
  radius?: number;
  chartHeight?: number;
  enableInteraction?: boolean;
}

// Futuristic color palette
const FUTURISTIC_COLORS = [
  { base: '#FF006E', glow: '#FF4494' }, // Pink
  { base: '#FB5607', glow: '#FF7A3D' }, // Orange  
  { base: '#FFBE0B', glow: '#FFD23F' }, // Yellow
  { base: '#8338EC', glow: '#A663F5' }, // Purple
  { base: '#3A86FF', glow: '#5E9FFF' }, // Blue
  { base: '#06FFB4', glow: '#3AFFC7' }, // Cyan
  { base: '#FF5722', glow: '#FF8A65' }, // Deep Orange
  { base: '#E91E63', glow: '#F06292' }, // Pink
];

function PieSegment({ 
  startAngle, 
  endAngle, 
  color, 
  glowColor, 
  radius, 
  height, 
  value, 
  label,
  hovered,
  onClick,
  onHover 
}: PieSegmentProps) {
  const meshRef = useRef<THREE.Mesh>(null);
  const glowRef = useRef<THREE.Mesh>(null);
  
  // Create the pie segment geometry
  const geometry = useMemo(() => {
    try {
      const shape = new THREE.Shape();
      const innerRadius = radius * 0.4;
      const outerRadius = radius;
      
      // Create the pie slice shape
      shape.moveTo(0, 0);
      shape.lineTo(Math.cos(startAngle) * innerRadius, Math.sin(startAngle) * innerRadius);
      
      // Outer arc
      shape.absarc(0, 0, outerRadius, startAngle, endAngle, false);
      shape.lineTo(Math.cos(endAngle) * innerRadius, Math.sin(endAngle) * innerRadius);
      
      // Inner arc (reverse direction)
      shape.absarc(0, 0, innerRadius, endAngle, startAngle, true);
      
      const extrudeSettings = {
        depth: height,
        bevelEnabled: true,
        bevelThickness: 0.05,
        bevelSize: 0.02,
        bevelSegments: 8,
      };
      
      return new THREE.ExtrudeGeometry(shape, extrudeSettings);
    } catch (error) {
      console.warn('Error creating pie segment geometry:', error);
      // Fallback to a simple box geometry
      return new THREE.BoxGeometry(1, 1, height);
    }
  }, [startAngle, endAngle, radius, height]);

  // Animate the segment
  useFrame(() => {
    if (meshRef.current && glowRef.current) {
      try {
        const targetScale = hovered ? 1.05 : 1;
        const targetZ = hovered ? height * 0.1 : 0;
        
        meshRef.current.scale.lerp(new THREE.Vector3(targetScale, targetScale, targetScale), 0.1);
        meshRef.current.position.z = THREE.MathUtils.lerp(meshRef.current.position.z, targetZ, 0.1);
        
        glowRef.current.scale.copy(meshRef.current.scale);
        glowRef.current.position.copy(meshRef.current.position);
      } catch (error) {
        console.warn('Error in animation frame:', error);
      }
    }
  });

  return (
    <group>
      {/* Glow effect */}
      <mesh
        ref={glowRef}
        geometry={geometry}
        scale={1.02}
        position={[0, 0, -0.01]}
      >
        <meshBasicMaterial
          color={glowColor}
          transparent
          opacity={0.3}
          side={THREE.DoubleSide}
        />
      </mesh>
      
      {/* Main segment */}
      <mesh
        ref={meshRef}
        geometry={geometry}
        onClick={onClick}
        onPointerEnter={() => onHover?.(true)}
        onPointerLeave={() => onHover?.(false)}
      >
        <meshStandardMaterial
          color={color}
          metalness={0.8}
          roughness={0.2}
          emissive={color}
          emissiveIntensity={hovered ? 0.3 : 0.1}
          transparent
          opacity={0.9}
        />
      </mesh>
      
      {/* Label */}
      {hovered && (
        <Suspense fallback={null}>
          <Text
            position={[
              Math.cos((startAngle + endAngle) / 2) * (radius * 0.7),
              Math.sin((startAngle + endAngle) / 2) * (radius * 0.7),
              height + 0.2
            ]}
            fontSize={0.3}
            color="white"
            anchorX="center"
            anchorY="middle"
          >
            {`${label}: ${value}%`}
          </Text>
        </Suspense>
      )}
    </group>
  );
}

function ReflectiveFloor({ radius }: { radius: number }) {
  return (
    <mesh position={[0, 0, -0.5]} rotation={[-Math.PI / 2, 0, 0]}>
      <planeGeometry args={[radius * 3, radius * 3]} />
      <meshStandardMaterial
        color="#0a0a0a"
        metalness={1}
        roughness={0.1}
        transparent
        opacity={0.3}
      />
    </mesh>
  );
}

function Scene({ data, radius, chartHeight, enableInteraction }: {
  data: ChartData[];
  radius: number;
  chartHeight: number;
  enableInteraction: boolean;
}) {
  const [hoveredIndex, setHoveredIndex] = React.useState<number | null>(null);
  
  // Calculate angles for each segment
  const segments = useMemo(() => {
    try {
      const total = data.reduce((sum, item) => sum + item.value, 0);
      let currentAngle = -Math.PI / 2; // Start from top
      
      return data.map((item, index) => {
        const angle = (item.value / total) * Math.PI * 2;
        const segment = {
          ...item,
          startAngle: currentAngle,
          endAngle: currentAngle + angle,
          index,
        };
        currentAngle += angle;
        return segment;
      });
    } catch (error) {
      console.warn('Error calculating pie segments:', error);
      return [];
    }
  }, [data]);

  return (
    <>
      {/* Lighting */}
      <ambientLight intensity={0.3} />
      <pointLight position={[10, 10, 10]} intensity={1} color="#ffffff" />
      <pointLight position={[-10, -10, 5]} intensity={0.5} color="#4da6ff" />
      <spotLight
        position={[0, 0, 10]}
        angle={Math.PI / 4}
        penumbra={0.5}
        intensity={0.8}
        castShadow
      />
      
      {/* Pie segments */}
      {segments.map((segment, index) => (
        <PieSegment
          key={index}
          startAngle={segment.startAngle}
          endAngle={segment.endAngle}
          color={segment.color}
          glowColor={segment.glowColor}
          radius={radius}
          height={chartHeight}
          value={segment.value}
          label={segment.label}
          hovered={hoveredIndex === index}
          onClick={() => enableInteraction && console.log(`Clicked: ${segment.label}`)}
          onHover={(hovered) => enableInteraction && setHoveredIndex(hovered ? index : null)}
        />
      ))}
      
      {/* Reflective floor */}
      <ReflectiveFloor radius={radius} />
      
      {/* Controls */}
      <OrbitControls
        enablePan={false}
        enableZoom={true}
        enableRotate={true}
        maxPolarAngle={Math.PI / 2}
        minDistance={3}
        maxDistance={10}
      />
    </>
  );
}

// Error boundary component for Three.js
class ThreeJSErrorBoundary extends React.Component<
  { children: React.ReactNode; fallback: React.ReactNode },
  { hasError: boolean }
> {
  constructor(props: { children: React.ReactNode; fallback: React.ReactNode }) {
    super(props);
    this.state = { hasError: false };
  }

  static getDerivedStateFromError() {
    return { hasError: true };
  }

  componentDidCatch(error: Error, errorInfo: React.ErrorInfo) {
    console.warn('Three.js Error:', error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return this.props.fallback;
    }

    return this.props.children;
  }
}

export default function Futuristic3DPieChart({
  data,
  width = 600,
  height = 400,
  radius = 2,
  chartHeight = 0.5,
  enableInteraction = true,
}: Futuristic3DPieChartProps) {
  // Validate data
  if (!data || data.length === 0) {
    return (
      <div style={{ width, height, display: 'flex', alignItems: 'center', justifyContent: 'center' }}>
        <div style={{ color: '#666', fontSize: '16px' }}>No data available</div>
      </div>
    );
  }

  // Transform data to include colors if not provided
  const processedData = useMemo(() => {
    return data.map((item, index) => ({
      ...item,
      color: item.color || FUTURISTIC_COLORS[index % FUTURISTIC_COLORS.length].base,
      glowColor: item.glowColor || FUTURISTIC_COLORS[index % FUTURISTIC_COLORS.length].glow,
    }));
  }, [data]);

  // Fallback component for when WebGL is not available
  const FallbackChart = () => (
    <div style={{ 
      width, 
      height,
      background: 'radial-gradient(ellipse at center, rgba(20, 184, 166, 0.05) 0%, transparent 70%)',
      display: 'flex',
      alignItems: 'center',
      justifyContent: 'center',
      borderRadius: '12px',
      border: '1px solid rgba(20, 184, 166, 0.3)',
    }}>
      <div style={{ textAlign: 'center', color: '#666' }}>
        <div style={{ fontSize: '16px', marginBottom: '8px' }}>3D Chart Not Available</div>
        <div style={{ fontSize: '12px' }}>WebGL not supported on this device</div>
      </div>
    </div>
  );

  return (
    <ThreeJSErrorBoundary fallback={<FallbackChart />}>
      <div 
        style={{ 
          width, 
          height,
          background: 'radial-gradient(ellipse at center, rgba(20, 184, 166, 0.05) 0%, transparent 70%)',
          position: 'relative',
          borderRadius: '12px',
          overflow: 'hidden',
        }}
      >
        {/* Ambient glow effect */}
        <div
          style={{
            position: 'absolute',
            bottom: 0,
            left: 0,
            right: 0,
            height: '50%',
            background: 'linear-gradient(to bottom, rgba(20, 184, 166, 0.1) 0%, transparent 50%)',
            filter: 'blur(10px)',
            pointerEvents: 'none',
          }}
        />
        
        <Suspense fallback={<FallbackChart />}>
          <Canvas
            camera={{ position: [0, 0, 6], fov: 50 }}
            style={{ background: 'transparent' }}
            onCreated={(state) => {
              // Check if WebGL is available
              try {
                const gl = state.gl.getContext();
                if (!gl || !gl.getExtension('WEBGL_lose_context')) {
                  console.warn('WebGL not fully supported');
                }
              } catch (error) {
                console.warn('WebGL check failed:', error);
              }
            }}
          >
            <Scene
              data={processedData}
              radius={radius}
              chartHeight={chartHeight}
              enableInteraction={enableInteraction}
            />
          </Canvas>
        </Suspense>
        
        {/* Legend */}
        <div style={{
          position: 'absolute',
          top: 16,
          right: 16,
          background: 'rgba(0, 0, 0, 0.8)',
          padding: '12px',
          borderRadius: '8px',
          border: '1px solid rgba(20, 184, 166, 0.3)',
          backdropFilter: 'blur(10px)',
        }}>
          {processedData.map((item, index) => (
            <div
              key={index}
              style={{
                display: 'flex',
                alignItems: 'center',
                marginBottom: '8px',
                fontSize: '12px',
                color: 'white',
              }}
            >
              <div
                style={{
                  width: '12px',
                  height: '12px',
                  backgroundColor: item.color,
                  marginRight: '8px',
                  borderRadius: '2px',
                  boxShadow: `0 0 8px ${item.glowColor}`,
                }}
              />
              <span>{item.label}: {item.value}%</span>
            </div>
          ))}
        </div>
      </div>
    </ThreeJSErrorBoundary>
  );
}

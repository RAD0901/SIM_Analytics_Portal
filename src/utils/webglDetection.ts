/**
 * WebGL Detection and 3D Chart Compatibility Utilities
 */

export interface WebGLCapabilities {
  hasWebGL: boolean;
  hasWebGL2: boolean;
  maxTextureSize: number;
  renderer: string;
  vendor: string;
  version: string;
  isCompatible: boolean;
}

/**
 * Detects WebGL capabilities and compatibility for 3D charts
 */
export function detectWebGLCapabilities(): WebGLCapabilities {
  const canvas = document.createElement('canvas');
  const capabilities: WebGLCapabilities = {
    hasWebGL: false,
    hasWebGL2: false,
    maxTextureSize: 0,
    renderer: 'Unknown',
    vendor: 'Unknown',
    version: 'Unknown',
    isCompatible: false
  };

  try {
    // Test WebGL 1.0
    const gl = canvas.getContext('webgl') || canvas.getContext('experimental-webgl') as WebGLRenderingContext | null;
    if (gl) {
      capabilities.hasWebGL = true;
      
      // Get renderer info
      const debugInfo = gl.getExtension('WEBGL_debug_renderer_info');
      if (debugInfo) {
        capabilities.renderer = gl.getParameter(debugInfo.UNMASKED_RENDERER_WEBGL) || 'Unknown';
        capabilities.vendor = gl.getParameter(debugInfo.UNMASKED_VENDOR_WEBGL) || 'Unknown';
      }
      
      capabilities.version = gl.getParameter(gl.VERSION) || 'Unknown';
      capabilities.maxTextureSize = gl.getParameter(gl.MAX_TEXTURE_SIZE) || 0;
    }

    // Test WebGL 2.0
    const gl2 = canvas.getContext('webgl2') as WebGL2RenderingContext | null;
    if (gl2) {
      capabilities.hasWebGL2 = true;
    }

    // Determine overall compatibility
    capabilities.isCompatible = capabilities.hasWebGL && 
                               capabilities.maxTextureSize >= 1024 &&
                               !capabilities.renderer.toLowerCase().includes('software');

  } catch (error) {
    console.warn('WebGL detection failed:', error);
    capabilities.isCompatible = false;
  }

  return capabilities;
}

/**
 * Quick check if 3D charts should be available
 */
export function is3DChartsSupported(): boolean {
  try {
    const capabilities = detectWebGLCapabilities();
    return capabilities.isCompatible;
  } catch {
    return false;
  }
}

/**
 * Get user-friendly compatibility message
 */
export function getCompatibilityMessage(capabilities: WebGLCapabilities): string {
  if (capabilities.isCompatible) {
    return "3D charts are supported on your system";
  }
  
  if (!capabilities.hasWebGL) {
    return "WebGL is not supported in your browser";
  }
  
  if (capabilities.renderer.toLowerCase().includes('software')) {
    return "Hardware acceleration is not available";
  }
  
  if (capabilities.maxTextureSize < 1024) {
    return "Graphics capabilities are limited";
  }
  
  return "3D charts may not work optimally on your system";
}

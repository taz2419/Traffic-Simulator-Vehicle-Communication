import numpy as np
import trafficSimulator
from trafficSimulator import *
from trafficSimulator.core.vehicle import Vehicle, Bus
from trafficSimulator.core.vehicle_generator import VehicleGenerator


def apply_sim_patch():

    try:
        from trafficSimulator.segment import Segment
        original_get_point = Segment.get_point
        def _safe_get_point(self, progress):
            return original_get_point(self, max(0.0, min(1.0, float(progress))))
        Segment.get_point = _safe_get_point
    except:
        pass

apply_sim_patch()



def create_single_ring(sim, center, radius, segments=8):

    cx, cy = center
    step = 2 * np.pi / segments
    half_step = step / 2
    ctrl_radius = radius / np.cos(half_step)

    pts = []
    ctrls = []
    for i in range(segments):
        angle = i * step
        pts.append((cx + radius * np.cos(angle), cy + radius * np.sin(angle)))
        ctrl_angle = angle + half_step
        ctrls.append((cx + ctrl_radius * np.cos(ctrl_angle), cy + ctrl_radius * np.sin(ctrl_angle)))

    for j in range(segments):
        sim.create_quadratic_bezier_curve(pts[j], ctrls[j], pts[(j + 1) % segments])

def build_delhi_simulation():
    sim = Simulation()
    center = (0, 0)
    
    # Topology dimensions
    R_OUTER = 120
    R_INNER = 50
    R_GATE = (R_OUTER + R_INNER) / 2
    
    # 1. Concentric Circles
    create_single_ring(sim, center, R_INNER, segments=8)
    create_single_ring(sim, center, R_OUTER, segments=8)

    # 2. Western Radial Roads - Four separate roads at different angles
    # Road 1 at 135° (Northwest) - connects to both circles
    angle = np.radians(135)
    p_inner = (R_INNER*np.cos(angle), R_INNER*np.sin(angle))
    p_outer = (R_OUTER*np.cos(angle), R_OUTER*np.sin(angle))
    p_gate = (R_GATE*np.cos(angle), R_GATE*np.sin(angle))
    p_ext = (350*np.cos(angle), 350*np.sin(angle))
    sim.create_segment(p_ext, p_outer)    # Segment 16: ext→outer at 135°
    sim.create_segment(p_outer, p_inner)  # Segment 17: outer→inner at 135°
    sim.create_segment(p_inner, p_outer)  # Segment 18: inner→outer at 135°
    sim.create_segment(p_outer, p_ext)    # Segment 19: outer→ext at 135°
    
    # Road 2 at 180° (West) - connects to both circles
    angle = np.radians(180)
    p_inner = (R_INNER*np.cos(angle), R_INNER*np.sin(angle))
    p_outer = (R_OUTER*np.cos(angle), R_OUTER*np.sin(angle))
    p_gate = (R_GATE*np.cos(angle), R_GATE*np.sin(angle))
    p_ext = (350*np.cos(angle), 350*np.sin(angle))
    sim.create_segment(p_ext, p_outer)    # Segment 20: ext→outer at 180°
    sim.create_segment(p_outer, p_inner)  # Segment 21: outer→inner at 180°
    sim.create_segment(p_inner, p_outer)  # Segment 22: inner→outer at 180°
    sim.create_segment(p_outer, p_ext)    # Segment 23: outer→ext at 180°
    
    # Road 3 at 225° (Southwest) - connects to both circles
    angle = np.radians(225)
    p_inner = (R_INNER*np.cos(angle), R_INNER*np.sin(angle))
    p_outer = (R_OUTER*np.cos(angle), R_OUTER*np.sin(angle))
    p_gate = (R_GATE*np.cos(angle), R_GATE*np.sin(angle))
    p_ext = (350*np.cos(angle), 350*np.sin(angle))
    sim.create_segment(p_ext, p_outer)    # Segment 24: ext→outer at 225°
    sim.create_segment(p_outer, p_inner)  # Segment 25: outer→inner at 225°
    sim.create_segment(p_inner, p_outer)  # Segment 26: inner→outer at 225°
    sim.create_segment(p_outer, p_ext)    # Segment 27: outer→ext at 225°
    
    # Road 4 at 270° (South) - connects to both circles
    angle = np.radians(270)
    p_inner = (R_INNER*np.cos(angle), R_INNER*np.sin(angle))
    p_outer = (R_OUTER*np.cos(angle), R_OUTER*np.sin(angle))
    p_gate = (R_GATE*np.cos(angle), R_GATE*np.sin(angle))
    p_ext = (350*np.cos(angle), 350*np.sin(angle))
    sim.create_segment(p_ext, p_outer)    # Segment 28: ext→outer at 270°
    sim.create_segment(p_outer, p_inner)  # Segment 29: outer→inner at 270°
    sim.create_segment(p_inner, p_outer)  # Segment 30: inner→outer at 270°
    sim.create_segment(p_outer, p_ext)    # Segment 31: outer→ext at 270°

    # 3. Eastern SQUARE Block
    k_val = 20     
    y_corner = 200 
    
    disc = 8*R_INNER**2 - 4*k_val**2
    x_int = (2*k_val + np.sqrt(max(disc, 0))) / 4
    y_int = x_int - k_val
    
    p_int_top = (x_int, y_int)        
    p_int_bot = (x_int, -y_int)       
    p_top     = (k_val + y_corner, y_corner) 
    p_right   = (k_val + 2*y_corner, 0)      
    p_bot     = (k_val + y_corner, -y_corner) 
    
    # Gate points between inner circle and square corners
    p_gate_top = ((x_int + p_top[0]) / 2, (y_int + p_top[1]) / 2)
    p_gate_bot = ((x_int + p_bot[0]) / 2, (-y_int + p_bot[1]) / 2)
    
    # Split square-to-inner connections with gates
    sim.create_segment(p_int_top, p_gate_top)
    sim.create_segment(p_gate_top, p_top)
    sim.create_segment(p_top, p_right)
    sim.create_segment(p_right, p_bot)
    sim.create_segment(p_bot, p_gate_bot)
    sim.create_segment(p_gate_bot, p_int_bot)

    # Connectivity Map to map out possible next segments
    
    def build_connectivity_map(sim):
        
        connectivity_map = {}
        tolerance = 2.0  # Distance tolerance for matching points
        
        for i, segment in enumerate(sim.segments):
            connectivity_map[i] = []
            segment_end = segment.points[-1]
            
            # Find all segments that start where segment i ends
            for j, other_segment in enumerate(sim.segments):
                other_start = other_segment.points[0]
                
                # Check if endpoint matches startpoint (within tolerance)
                distance = ((segment_end[0] - other_start[0])**2 + 
                           (segment_end[1] - other_start[1])**2)**0.5
                
                if distance < tolerance:
                    connectivity_map[i].append(j)
        
        return connectivity_map
    

    # DYNAMIC PATH GENERATION using connectivity map
   
    connectivity_map = build_connectivity_map(sim)
    
    # opposite-direction pairs to avoid (same radial, opposite direction)
    opposite_pairs = {
        16: 19, 19: 16,  # 135° ext↔ext
        17: 18, 18: 17,  # 135° inner↔inner
        20: 23, 23: 20,  # 180° ext↔ext
        21: 22, 22: 21,  # 180° inner↔inner
        24: 27, 27: 24,  # 225° ext↔ext
        25: 26, 26: 25,  # 225° inner↔inner
        28: 31, 31: 28,  # 270° ext↔ext
        29: 30, 30: 29,  # 270° inner↔inner
    }
    
    def is_inner_circle_congested(sim):
        #Check if inner circle has 20+ vehicles
        inner_circle_segments = {17, 18, 21, 22, 25, 26, 29, 30, 37, 32, 0, 1, 2, 3, 4, 5, 6, 7}
        inner_count = 0
        
        for vehicle in sim.vehicles.values():
            if vehicle.path and vehicle.current_road_index < len(vehicle.path):
                segment_id = vehicle.path[vehicle.current_road_index]
                if segment_id in inner_circle_segments:
                    inner_count += 1
        
        return inner_count >= 20
    
    def generate_random_path(is_bus=False):
        #Generate vehicle path using connectivity map with minimum number of 7 segments
        import random
        
        # Check if inner circle is congested
        inner_congested = is_inner_circle_congested(sim)
        inner_circle_segments = {17, 18, 21, 22, 25, 26, 29, 30, 37, 32, 0, 1, 2, 3, 4, 5, 6, 7}
        
        # Ground rule 1: Origin segments only
        origin_segments = [16, 20, 24, 28, 36]
        start_segment = random.choice(origin_segments)
        
        path = [start_segment]
        current = start_segment
        min_segments = 7  # Minimum segments to traverse
        max_steps = random.randint(min_segments, 10)  # Maximum path length (7-10 segments)
        steps = 0
        
        while steps < max_steps:
            # Get connected segments from current position
            connected = connectivity_map.get(current, [])
            
            if not connected:
                # No valid next segments
                if len(path) >= min_segments:
                    break  # Path is long enough, stop gracefully
                else:
                    break
            
            # Filter based on constraints
            valid_next = []
            
            if is_bus:
                # Buses stay on outer circle (segments 8-15) and approaching (16,20,24,28,36)
                valid_next = [seg for seg in connected if seg in list(range(8, 16)) + [16, 20, 24, 28, 36]]
            else:
                # Cars can go anywhere that's connected
                valid_next = connected
                
                # If inner circle is congested, avoid inner circle segments
                if inner_congested:
                    valid_next = [seg for seg in valid_next if seg not in inner_circle_segments]
            
            # Remove opposite direction pairs (avoid reversing on same radial road)
            valid_next = [seg for seg in valid_next if seg != opposite_pairs.get(current)]
            
            if not valid_next:
                # No valid segments respecting constraints
                if len(path) >= min_segments:
                    break
                else:
                    break
            
            # random pick from valid segments
            next_seg = random.choice(valid_next)
            path.append(next_seg)
            current = next_seg
            steps += 1
        
        # minimum path length check
        if len(path) < min_segments:
            pass
        
        return path
    
    # Vehicle generator with dynamic path generation
    #path generation function called at spawn time to incporoate real-time congestion
    sim.create_vehicle_generator(
        vehicle_rate=100,
        vehicles=[
            # Cars with dynamic paths (function reference, not result)
            (20, {'path_generator': lambda: generate_random_path(is_bus=False), 'v': 16.6}),
            (20, {'path_generator': lambda: generate_random_path(is_bus=False), 'v': 16.6}),
            (20, {'path_generator': lambda: generate_random_path(is_bus=False), 'v': 16.6}),
            
            # Buses with dynamic paths (function reference, not result)
            (10, {'class': Bus, 'path_generator': lambda: generate_random_path(is_bus=True), 'v': 12.0}),
            (10, {'class': Bus, 'path_generator': lambda: generate_random_path(is_bus=True), 'v': 12.0}),
        ]
    )
    
    return sim

if __name__ == '__main__':
    sim = build_delhi_simulation()
    win = Window(sim)
    win.zoom = 0.25 
    win.run()
    win.show()
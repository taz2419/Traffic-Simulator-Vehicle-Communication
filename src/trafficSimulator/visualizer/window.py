import dearpygui.dearpygui as dpg


class Window:
    def __init__(self, simulation):
        self.simulation = simulation

        self.zoom = 7
        self.offset = (0, 0)
        self.speed = 1

        self.is_running = False

        self.is_dragging = False
        self.old_offset = (0, 0)
        self.zoom_speed = 1

        self.setup()
        self.setup_themes()
        self.create_windows()
        self.create_handlers()
        self.resize_windows()

    def setup(self):
        dpg.create_context()
        dpg.create_viewport(title="TrafficSimulator", width=1280, height=720)
        dpg.setup_dearpygui()

    def setup_themes(self):
        with dpg.theme() as global_theme:

            with dpg.theme_component(dpg.mvAll):
                dpg.add_theme_style(dpg.mvStyleVar_FrameRounding, 5, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_FrameBorderSize, 1, category=dpg.mvThemeCat_Core)
                dpg.add_theme_style(dpg.mvStyleVar_WindowBorderSize, 0, category=dpg.mvThemeCat_Core)
                # dpg.add_theme_style(dpg.mvStyleVar_ItemSpacing, (8, 6), category=dpg.mvThemeCat_Core)
                dpg.add_theme_color(dpg.mvThemeCol_Button, (90, 90, 95))
                dpg.add_theme_color(dpg.mvThemeCol_Header, (0, 91, 140))
            with dpg.theme_component(dpg.mvInputInt):
                dpg.add_theme_color(dpg.mvThemeCol_FrameBg, (90, 90, 95), category=dpg.mvThemeCat_Core)
            #     dpg.add_theme_style(dpg.mvStyleVar_FrameRounding, 5, category=dpg.mvThemeCat_Core)

        dpg.bind_theme(global_theme)

        # dpg.show_style_editor()

        with dpg.theme(tag="RunButtonTheme"):
            with dpg.theme_component(dpg.mvButton):
                dpg.add_theme_color(dpg.mvThemeCol_Button, (5, 150, 18))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, (12, 207, 23))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, (2, 120, 10))

        with dpg.theme(tag="StopButtonTheme"):
            with dpg.theme_component(dpg.mvButton):
                dpg.add_theme_color(dpg.mvThemeCol_Button, (150, 5, 18))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonHovered, (207, 12, 23))
                dpg.add_theme_color(dpg.mvThemeCol_ButtonActive, (120, 2, 10))


    def create_windows(self):
        dpg.add_window(
            tag="MainWindow",
            label="Simulation",
            no_close=True,
            no_collapse=True,
            no_resize=True,
            no_move=True
        )
        
        dpg.add_draw_node(tag="OverlayCanvas", parent="MainWindow")
        dpg.add_draw_node(tag="Canvas", parent="MainWindow")

        with dpg.window(
            tag="ControlsWindow",
            label="Controls",
            no_close=True,
            no_collapse=True,
            no_resize=True,
            no_move=True
        ):
            with dpg.collapsing_header(label="Simulation Control", default_open=True):

                with dpg.group(horizontal=True):
                    dpg.add_button(label="Run", tag="RunStopButton", callback=self.toggle)
                    dpg.add_button(label="Next frame", callback=self.simulation.update)

                dpg.add_slider_int(tag="SpeedInput", label="Speed", min_value=1, max_value=100,default_value=1, callback=self.set_speed)
            
            with dpg.collapsing_header(label="Simulation Status", default_open=True):

                with dpg.table(header_row=False):
                    dpg.add_table_column()
                    dpg.add_table_column()
                    
                    with dpg.table_row():
                        dpg.add_text("Status:")
                        dpg.add_text("_", tag="StatusText")

                    with dpg.table_row():
                        dpg.add_text("Time:")
                        dpg.add_text("_s", tag="TimeStatus")

                    with dpg.table_row():
                        dpg.add_text("Frame:")
                        dpg.add_text("_", tag="FrameStatus")
            
            with dpg.collapsing_header(label="Traffic Information", default_open=True):
                with dpg.table(header_row=False):
                    dpg.add_table_column()
                    dpg.add_table_column()
                    
                    with dpg.table_row():
                        dpg.add_text("Outer Circle:")
                        dpg.add_text("0", tag="OuterCircleCount")
                    
                    with dpg.table_row():
                        dpg.add_text("Approaching:")
                        dpg.add_text("0", tag="ApproachingCount")
                    
                    with dpg.table_row():
                        dpg.add_text("Inner Circle:")
                        dpg.add_text("0", tag="InnerCircleCount")
            
            
            with dpg.collapsing_header(label="Camera Control", default_open=True):
    
                dpg.add_slider_float(tag="ZoomSlider", label="Zoom", min_value=0.1, max_value=100, default_value=self.zoom,callback=self.set_offset_zoom)            
                with dpg.group():
                    dpg.add_slider_float(tag="OffsetXSlider", label="X Offset", min_value=-100, max_value=100, default_value=self.offset[0], callback=self.set_offset_zoom)
                    dpg.add_slider_float(tag="OffsetYSlider", label="Y Offset", min_value=-100, max_value=100, default_value=self.offset[1], callback=self.set_offset_zoom)

    def resize_windows(self):
        width = dpg.get_viewport_width()
        height = dpg.get_viewport_height()

        dpg.set_item_width("ControlsWindow", 300)
        dpg.set_item_height("ControlsWindow", height-38)
        dpg.set_item_pos("ControlsWindow", (0, 0))

        dpg.set_item_width("MainWindow", width-315)
        dpg.set_item_height("MainWindow", height-38)
        dpg.set_item_pos("MainWindow", (300, 0))

    def create_handlers(self):
        with dpg.handler_registry():
            dpg.add_mouse_down_handler(callback=self.mouse_down)
            dpg.add_mouse_drag_handler(callback=self.mouse_drag)
            dpg.add_mouse_release_handler(callback=self.mouse_release)
            dpg.add_mouse_wheel_handler(callback=self.mouse_wheel)
        dpg.set_viewport_resize_callback(self.resize_windows)

    def update_panels(self):
        # Update status text
        if self.is_running:
            dpg.set_value("StatusText", "Running")
            dpg.configure_item("StatusText", color=(0, 255, 0))
        else:
            dpg.set_value("StatusText", "Stopped")
            dpg.configure_item("StatusText", color=(255, 0, 0))
        
        # Update time and frame text
        dpg.set_value("TimeStatus", f"{self.simulation.t:.2f}s")
        dpg.set_value("FrameStatus", self.simulation.frame_count)
        
        # Count vehicles by location
        outer_circle_segments = {8, 9, 10, 11, 12, 13, 14, 15}
        approaching_segments = {16, 20, 24, 28, 36}
        inner_circle_segments = {17, 18, 21, 22, 25, 26, 29, 30, 37, 0, 1, 2, 3, 4, 5, 6, 7}
        
        outer_count = 0
        approaching_count = 0
        inner_count = 0
        
        for vehicle in self.simulation.vehicles.values():
            # Get actual segment ID from vehicle's path
            if vehicle.path and vehicle.current_road_index < len(vehicle.path):
                segment_id = vehicle.path[vehicle.current_road_index]
                if segment_id in outer_circle_segments:
                    outer_count += 1
                elif segment_id in approaching_segments:
                    approaching_count += 1
                elif segment_id in inner_circle_segments:
                    inner_count += 1
        
        dpg.set_value("OuterCircleCount", outer_count)
        dpg.set_value("ApproachingCount", approaching_count)
        dpg.set_value("InnerCircleCount", inner_count)

        


    def mouse_down(self):
        if not self.is_dragging:
            if dpg.is_item_hovered("MainWindow"):
                self.is_dragging = True
                self.old_offset = self.offset
        
    def mouse_drag(self, sender, app_data):
        if self.is_dragging:
            self.offset = (
                self.old_offset[0] + app_data[1]/self.zoom,
                self.old_offset[1] + app_data[2]/self.zoom
            )

    def mouse_release(self):
        self.is_dragging = False

    def mouse_wheel(self, sender, app_data):
        if dpg.is_item_hovered("MainWindow"):
            self.zoom_speed = 1 + 0.01*app_data

    def update_inertial_zoom(self, clip=0.005):
        if self.zoom_speed != 1:
            self.zoom *= self.zoom_speed
            self.zoom_speed = 1 + (self.zoom_speed - 1) / 1.05
        if abs(self.zoom_speed - 1) < clip:
            self.zoom_speed = 1

    def update_offset_zoom_slider(self):
        dpg.set_value("ZoomSlider", self.zoom)
        dpg.set_value("OffsetXSlider", self.offset[0])
        dpg.set_value("OffsetYSlider", self.offset[1])

    def set_offset_zoom(self):
        self.zoom = dpg.get_value("ZoomSlider")
        self.offset = (dpg.get_value("OffsetXSlider"), dpg.get_value("OffsetYSlider"))

    def set_speed(self):
        self.speed = dpg.get_value("SpeedInput")


    def to_screen(self, x, y):
        return (
            self.canvas_width/2 + (x + self.offset[0] ) * self.zoom,
            self.canvas_height/2 + (y + self.offset[1]) * self.zoom
        )

    def to_world(self, x, y):
        return (
            (x - self.canvas_width/2) / self.zoom - self.offset[0],
            (y - self.canvas_height/2) / self.zoom - self.offset[1] 
        )
    
    @property
    def canvas_width(self):
        return dpg.get_item_width("MainWindow")

    @property
    def canvas_height(self):
        return dpg.get_item_height("MainWindow")


    def draw_bg(self, color=(250, 250, 250)):
        dpg.draw_rectangle(
            (-10, -10),
            (self.canvas_width+10, self.canvas_height+10), 
            thickness=0,
            fill=color,
            parent="OverlayCanvas"
        )

    def draw_axes(self, opacity=80):
        x_center, y_center = self.to_screen(0, 0)
        
        dpg.draw_line(
            (-10, y_center),
            (self.canvas_width+10, y_center),
            thickness=2, 
            color=(0, 0, 0, opacity),
            parent="OverlayCanvas"
        )
        dpg.draw_line(
            (x_center, -10),
            (x_center, self.canvas_height+10),
            thickness=2,
            color=(0, 0, 0, opacity),
            parent="OverlayCanvas"
        )

    def draw_grid(self, unit=10, opacity=50):
        x_start, y_start = self.to_world(0, 0)
        x_end, y_end = self.to_world(self.canvas_width, self.canvas_height)

        n_x = int(x_start / unit)
        n_y = int(y_start / unit)
        m_x = int(x_end / unit)+1
        m_y = int(y_end / unit)+1

        for i in range(n_x, m_x):
            dpg.draw_line(
                self.to_screen(unit*i, y_start - 10/self.zoom),
                self.to_screen(unit*i, y_end + 10/self.zoom),
                thickness=1,
                color=(0, 0, 0, opacity),
                parent="OverlayCanvas"
            )

        for i in range(n_y, m_y):
            dpg.draw_line(
                self.to_screen(x_start - 10/self.zoom, unit*i),
                self.to_screen(x_end + 10/self.zoom, unit*i),
                thickness=1,
                color=(0, 0, 0, opacity),
                parent="OverlayCanvas"
            )

    def draw_segments(self):
        for segment in self.simulation.segments:
            # Draw separator segments (if present) as a bold black line
            if hasattr(segment, 'is_separator') and segment.is_separator:
                width = getattr(segment, 'sep_width', 6.0)
                dpg.draw_polyline(segment.points, color=(0, 0, 0), thickness=width*self.zoom, parent="Canvas")
            # Draw walkways (sidewalks) as brown lines
            elif hasattr(segment, 'is_walkway') and segment.is_walkway:
                width = getattr(segment, 'walk_width', 2.0)
                dpg.draw_polyline(segment.points, color=(139, 69, 19), thickness=width*self.zoom, parent="Canvas")
            # Draw crosswalk stripes as sidewalk-textured rectangles
            elif hasattr(segment, 'is_crosswalk') and segment.is_crosswalk:
                self.draw_sidewalk_crosswalk(segment)
            else:
                # Regular road segments
                dpg.draw_polyline(segment.points, color=(180, 180, 220), thickness=3.5*self.zoom, parent="Canvas")
            #dpg.draw_arrow(segment.points[-1], segment.points[-2], thickness=0, size=2, color=(0, 0, 0, 50), parent="Canvas")
    
    def draw_sidewalk_crosswalk(self, segment):
        """Draw a crosswalk that looks like a concrete sidewalk with paving texture"""
        from math import atan2, cos, sin
        
        # Compute length and heading from segment points
        p0 = segment.points[0]
        p1 = segment.points[-1]
        dx = p1[0] - p0[0]
        dy = p1[1] - p0[1]
        length = (dx*dx + dy*dy) ** 0.5
        
        # Center point
        cx = (p0[0] + p1[0]) / 2.0
        cy = (p0[1] + p1[1]) / 2.0
        
        # Heading
        heading = atan2(dy, dx)
        thickness = getattr(segment, 'cross_thickness', 1.0)
        
        node = dpg.add_draw_node(parent="Canvas")
        
        # Draw base sidewalk rectangle with concrete color
        half_l = length/2.0
        half_t = thickness/2.0
        
        # Base concrete color
        dpg.draw_rectangle((-half_l, -half_t), (half_l, half_t), 
                          color=(210, 210, 210), fill=(210, 210, 210), parent=node)
        
        # Add dark border for depth
        dpg.draw_rectangle((-half_l, -half_t), (half_l, half_t), 
                          color=(170, 170, 170), thickness=0.15, parent=node)
        
        # Add paving stone lines (perpendicular to the direction)
        num_lines = int(length / 1.5)  # One line every 1.5 units
        for i in range(1, num_lines):
            x_pos = -half_l + (i * length / num_lines)
            # Draw line across the width
            dpg.draw_line((x_pos, -half_t), (x_pos, half_t), 
                         color=(160, 160, 160), thickness=0.12, parent=node)
        
        # Add horizontal lines for grid pattern
        dpg.draw_line((-half_l, -half_t*0.5), (half_l, -half_t*0.5), 
                     color=(160, 160, 160), thickness=0.12, parent=node)
        dpg.draw_line((-half_l, half_t*0.5), (half_l, half_t*0.5), 
                     color=(160, 160, 160), thickness=0.12, parent=node)
        
        translate = dpg.create_translation_matrix((cx, cy, 0))
        rotate = dpg.create_rotation_matrix(heading, [0, 0, 1])
        dpg.apply_transform(node, translate*rotate)

    def draw_vehicles(self):
        for segment in self.simulation.segments:
            for vehicle_id in segment.vehicles:
                vehicle = self.simulation.vehicles[vehicle_id]
                # Clamp progress to [0, 1] to avoid interpolation errors
                progress = max(0.0, min(1.0, vehicle.x / segment.get_length()))

                position = segment.get_point(progress)
                heading = segment.get_heading(progress)

                node = dpg.add_draw_node(parent="Canvas")
                dpg.draw_line(
                    (0, 0),
                    (vehicle.l, 0),
                    thickness=1.76*self.zoom,
                    color=vehicle.color,
                    parent=node
                )

                translate = dpg.create_translation_matrix(position)
                rotate = dpg.create_rotation_matrix(heading, [0, 0, 1])
                dpg.apply_transform(node, translate*rotate)

    def draw_pedestrians(self):
        # Draw pedestrians stored in simulation.pedestrians (if present)
        pedestrians = getattr(self.simulation, 'pedestrians', {})
        for ped in pedestrians.values():
            # ped has attributes: segment_index, x, size
            seg = self.simulation.segments[ped.segment_index]
            seg_len = seg.get_length()
            if seg_len == 0: continue
            progress = max(0.0, min(1.0, ped.x / seg_len))
            position = seg.get_point(progress)

            node = dpg.add_draw_node(parent="Canvas")
            half = ped.size / 2.0
            dpg.draw_rectangle((-half, -half), (half, half), color=(200, 0, 0), fill=(200, 0, 0), parent=node)
            translate = dpg.create_translation_matrix(position)
            dpg.apply_transform(node, translate)

    def apply_transformation(self):
        screen_center = dpg.create_translation_matrix([self.canvas_width/2, self.canvas_height/2, -0.01])
        translate = dpg.create_translation_matrix(self.offset)
        scale = dpg.create_scale_matrix([self.zoom, self.zoom])
        dpg.apply_transform("Canvas", screen_center*scale*translate)


    def render_loop(self):
        # Events
        self.update_inertial_zoom()
        self.update_offset_zoom_slider()

        # Remove old drawings
        dpg.delete_item("OverlayCanvas", children_only=True)
        dpg.delete_item("Canvas", children_only=True)
        # Update simulation first when running so visuals reflect current state
        if self.is_running:
            self.simulation.run(self.speed)
            # update pedestrians to match number of simulation steps
            self.update_pedestrians(self.speed)

        # New drawings
        self.draw_bg()
        self.draw_axes()
        self.draw_grid(unit=10)
        self.draw_grid(unit=50)
        self.draw_segments()
        self.draw_vehicles()
        self.draw_pedestrians()

        # Apply transformations
        self.apply_transformation()

        # Update panels
        self.update_panels()

        # Update simulation
        if self.is_running:
            self.simulation.run(self.speed)

    def show(self):
        dpg.show_viewport()
        while dpg.is_dearpygui_running():
            self.render_loop()
            dpg.render_dearpygui_frame()
        dpg.destroy_context()

    def update_pedestrians(self, steps=1):
        # Advance pedestrian positions by simulation.dt * steps
        pedestrians = getattr(self.simulation, 'pedestrians', None)
        if not pedestrians: return
        dt = getattr(self.simulation, 'dt', 1/60)
        
        for _ in range(steps):
            for ped in pedestrians.values():
                seg = self.simulation.segments[ped.segment_index]
                seg_len = seg.get_length()
                
                # advance along segment
                ped.x += ped.v * dt * ped.direction
                
                # Check if pedestrian reached end of current segment
                if ped.x >= seg_len:
                    # Move to next segment in path
                    if hasattr(ped, 'path') and len(ped.path) > 1:
                        ped.path_index = (ped.path_index + 1) % len(ped.path)
                        ped.segment_index = ped.path[ped.path_index]
                        ped.x = 0  # Start at beginning of new segment
                        
                        # If we looped back to start, reverse direction for variety
                        if ped.path_index == 0:
                            # Reverse the path to walk back
                            ped.path = ped.path[::-1]
                            ped.path_index = 0
                            ped.segment_index = ped.path[0]
                    else:
                        # Old behavior: bounce at end
                        ped.x = seg_len
                        ped.direction = -1
                        
                elif ped.x <= 0:
                    # Bounce at start (for old-style pedestrians without paths)
                    if not hasattr(ped, 'path') or len(ped.path) <= 1:
                        ped.x = 0
                        ped.direction = 1

    def run(self):
        self.is_running = True
        dpg.set_item_label("RunStopButton", "Stop")
        dpg.bind_item_theme("RunStopButton", "StopButtonTheme")

    def stop(self):
        self.is_running = False
        dpg.set_item_label("RunStopButton", "Run")
        dpg.bind_item_theme("RunStopButton", "RunButtonTheme")

    def toggle(self):
        if self.is_running: self.stop()
        else: self.run()
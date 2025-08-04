import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk
import cv2
import random
import math
import numpy as np


class Bee:
    def __init__(self, x, y, bee_id, crop_img=None):
        self.x = float(x)
        self.y = float(y)
        self.z = 20.0  # NEW: Z-axis position (altitude), starting at middle height
        self.id = bee_id
        self.vx = 0.0
        self.vy = 0.0
        self.vz = 0.0  # NEW: Z-axis velocity
        self.is_leader = False
        self.base_size = 20  # NEW: Base size for calculations
        self.color = (255, 255, 0)  # Yellow
        self.trail = []
        self.max_speed = 4
        self.max_z_speed = 2  # NEW: Maximum vertical speed
        self.min_z = 10  # NEW: Minimum altitude (ground level)
        self.max_z = 100  # NEW: Maximum altitude (sky level)

        # Physics parameters for leader movement
        self.angle = 0.0  # Direction in radians
        self.angle_speed = 0.0  # Angular velocity
        self.angular_friction = 0.35  # Angular friction coefficient
        self.acceleration_magnitude = 0.5
        self.rotation_speed = 0.1
        self.linear_friction = 0.88  # Linear friction coefficient
        self.z_friction = 0.90  # NEW: Z-axis friction
       
        # Yeni: Bee için kırpılmış görüntü (numpy array olarak)
        self.crop_img = crop_img  # OpenCV görüntüsü olacak

    @property
    def size(self):
        """NEW: Calculate size based on Z position (altitude)"""
        # Map Z position (10-100) to size multiplier (0.5-2.0)
        # Higher Z = larger size (closer to camera view from above)
        z_normalized = (self.z - self.min_z) / (self.max_z - self.min_z)
        size_multiplier = 0.5 + (z_normalized * 0.5)  # Range: 0.5x to 2.0x
        return int(self.base_size * size_multiplier)

    def set_as_leader(self, is_leader=True):
        self.is_leader = is_leader
        self.color = (0, 0, 255) if is_leader else (255, 255, 0)
        self.base_size = 25 if is_leader else 20

    def update_position(self, leader_bee=None):
        if self.is_leader:
            # Leader physics update - apply friction always
            self.angle_speed *= self.angular_friction
            self.angle += self.angle_speed
            
            # Apply linear friction
            self.vx *= self.linear_friction
            self.vy *= self.linear_friction
            self.vz *= self.z_friction  # NEW: Z-axis friction
            
            self.x += self.vx
            self.y += self.vy
            self.z += self.vz  # NEW: Update Z position
            
            # NEW: Keep Z within bounds
            self.z = max(self.min_z, min(self.max_z, self.z))
            
        elif leader_bee:
            dx = leader_bee.x - self.x
            dy = leader_bee.y - self.y
            dz = leader_bee.z - self.z  # NEW: Z-axis following
            distance = math.sqrt(dx * dx + dy * dy)

            if distance > 0:
                follow_distance = 60 + random.uniform(-40, 40)
                if distance > follow_distance:
                    self.vx += (dx / distance) * 1.2
                    self.vy += (dy / distance) * 1.2
                else:
                    self.vx += random.uniform(-1, 1)
                    self.vy += random.uniform(-1, 1)

                self.vx += random.uniform(-0.5, 0.5)
                self.vy += random.uniform(-0.5, 0.5)

            # NEW: Z-axis following for follower bees
            if abs(dz) > 10:  # Follow leader's altitude with some tolerance
                self.vz += (dz / abs(dz)) * 0.3 if dz != 0 else 0
            
            self.vz += random.uniform(-0.2, 0.2)  # Random Z movement

            speed = math.sqrt(self.vx * self.vx + self.vy * self.vy)
            if speed > self.max_speed:
                self.vx = (self.vx / speed) * self.max_speed
                self.vy = (self.vy / speed) * self.max_speed

            # NEW: Limit Z speed
            if abs(self.vz) > self.max_z_speed:
                self.vz = (self.vz / abs(self.vz)) * self.max_z_speed if self.vz != 0 else 0

            self.vx *= 0.95
            self.vy *= 0.95
            self.vz *= self.z_friction  # NEW: Apply Z friction
            
            self.x += self.vx
            self.y += self.vy
            self.z += self.vz  # NEW: Update Z position
            
            # NEW: Keep Z within bounds
            self.z = max(self.min_z, min(self.max_z, self.z))

        self.trail.append((int(self.x), int(self.y)))
        if len(self.trail) > 15:
            self.trail.pop(0)

    def apply_rotation(self, direction):
        """Apply rotation with physics"""
        if self.is_leader:
            self.angle_speed += direction * self.rotation_speed

    def apply_forward_movement(self):
        """Apply forward thrust with physics"""
        if self.is_leader:
            fx = self.acceleration_magnitude * math.cos(self.angle)
            fy = self.acceleration_magnitude * math.sin(self.angle)
            self.vx += fx
            self.vy += fy

    def apply_vertical_movement(self, direction):
        """NEW: Apply vertical movement (Z-axis)"""
        if self.is_leader:
            self.vz += direction * 0.5  # Vertical acceleration

    def move(self, canvas_width, canvas_height):
        if self.is_leader:
            self.x += self.vx
            self.y += self.vy
            self.z += self.vz  # NEW: Apply Z movement

            # Kenarlardan çıkmasını engelle
            self.x = max(0, min(self.x, canvas_width))
            self.y = max(0, min(self.y, canvas_height))
            self.z = max(self.min_z, min(self.z, self.max_z))  # NEW: Z bounds
        else:
            pass  # Takipçi arıların hareketi update_position içinde zaten tanımlı

    @staticmethod
    def draw_bees_on_frame(frame, bees, app_instance=None):
        # NEW: Sort bees by Z position (lower Z = drawn first, higher Z = drawn last)
        sorted_bees = sorted(bees, key=lambda bee: bee.z)
        
        for bee in sorted_bees:
            center = (int(bee.x), int(bee.y))
            
            # NEW: Add shadow effect for depth perception
            shadow_offset = int((bee.z - bee.min_z) / (bee.max_z - bee.min_z) * 10)
            shadow_center = (center[0] + shadow_offset, center[1] + shadow_offset)
            cv2.circle(frame, shadow_center, bee.size, (50, 50, 50), -1)  # Dark shadow
            
            # Draw main bee circle
            cv2.circle(frame, center, bee.size, bee.color, -1)

            # Draw direction indicator for leader
            if bee.is_leader:
                # Draw direction line
                line_length = 20 + int(bee.size * 0.6)  # Scale line with bee size
                end_x = int(bee.x + line_length * math.cos(bee.angle))
                end_y = int(bee.y + line_length * math.sin(bee.angle))
                cv2.line(frame, center, (end_x, end_y), (255, 255, 255), 2)

            # İz (trail) çizimi - scaled with bee size
            trail_thickness = max(1, bee.size // 20)
            for i in range(1, len(bee.trail)):
                cv2.line(frame, bee.trail[i - 1], bee.trail[i], bee.color, trail_thickness)
            
            # NEW: Draw altitude indicator (small number showing Z value)
            altitude_text = f"Z:{int(bee.z)}"
            cv2.putText(frame, altitude_text, (center[0] - 15, center[1] - bee.size - 5), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.35, (255, 255, 255), 1)
            
            # NEW: Draw ground height indicator for better terrain awareness
            if app_instance and hasattr(app_instance, 'terrain_enabled') and app_instance.terrain_enabled:
                ground_height = app_instance.get_ground_height(bee.x, bee.y) if hasattr(app_instance, 'get_ground_height') else 0
                terrain_text = f"G:{int(ground_height)}"
                cv2.putText(frame, terrain_text, (center[0] + 15, center[1] + bee.size + 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.3, (200, 200, 200), 1)

        return frame

class BeeDetector:
    def __init__(self):
        # Original blob detector parameters
        params = cv2.SimpleBlobDetector_Params()
        params.filterByArea = True
        params.minArea = 500
        params.maxArea = 5000
        params.filterByCircularity = False
        params.filterByConvexity = False
        params.filterByInertia = False
        self.blob_detector = cv2.SimpleBlobDetector_create(params)
        
        # Simple enhancement parameters
        self.min_area = 500
        self.max_area = 5000

    def detect_objects(self, frame):
        detections = []
        
        # Method 1: Your original contour detection (improved)
        contour_detections = self.detect_by_contours(frame)
        detections.extend(contour_detections)
        
        # Method 2: Color-based detection (simple yellow/brown detection)
        color_detections = self.detect_by_color(frame)
        detections.extend(color_detections)
        
        # Method 3: Enhanced blob detection
        blob_detections = self.detect_by_blobs(frame)
        detections.extend(blob_detections)
        
        # Remove duplicate detections (simple overlap removal)
        filtered_detections = self.remove_overlaps(detections)
        
        return filtered_detections
    
    def detect_by_contours(self, frame):
        """Your original method but with better preprocessing"""
        detections = []
        
        # Better preprocessing
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Enhance contrast
        clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)
        
        # Better blur
        blurred = cv2.GaussianBlur(enhanced, (7, 7), 0)
        
        # Edge detection
        edges = cv2.Canny(blurred, 40, 120)
        
        # Morphology (same as your original)
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))
        edges = cv2.dilate(edges, kernel, iterations=1)
        edges = cv2.erode(edges, kernel, iterations=1)
        
        # Find contours
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)

        for contour in contours:
            area = cv2.contourArea(contour)
            if self.min_area < area < self.max_area:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Skip detections too close to edges
                if x < 10 or y < 10 or x + w > frame.shape[1] - 10 or y + h > frame.shape[0] - 10:
                    continue
                
                # Calculate confidence based on area and shape
                confidence = min(100, (area / self.max_area) * 100)
                
                # Add shape check (bees are somewhat circular)
                perimeter = cv2.arcLength(contour, True)
                if perimeter > 0:
                    circularity = 4 * math.pi * area / (perimeter * perimeter)
                    if circularity > 0.3:  # Only accept somewhat round shapes
                        confidence += 20
                
                detections.append({
                    'x': x, 'y': y, 'w': w, 'h': h, 
                    'confidence': min(100, confidence),
                    'method': 'contours'
                })
        
        return detections
    
    def detect_by_color(self, frame):
        """Simple color-based detection for yellow/brown bees"""
        detections = []
        
        # Convert to HSV for better color detection
        hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
        
        # Define color ranges for bees (yellow and brown)
        # Yellow range
        lower_yellow = np.array([20, 50, 50])
        upper_yellow = np.array([30, 255, 255])
        
        # Brown range
        lower_brown = np.array([10, 50, 30])
        upper_brown = np.array([20, 255, 200])
        
        # Create masks
        mask_yellow = cv2.inRange(hsv, lower_yellow, upper_yellow)
        mask_brown = cv2.inRange(hsv, lower_brown, upper_brown)
        mask = cv2.bitwise_or(mask_yellow, mask_brown)
        
        # Clean up the mask
        kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (3, 3))
        mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, kernel)
        mask = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel)
        
        # Find contours in the color mask
        contours, _ = cv2.findContours(mask, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        for contour in contours:
            area = cv2.contourArea(contour)
            if self.min_area < area < self.max_area:
                x, y, w, h = cv2.boundingRect(contour)
                
                # Skip edge detections
                if x < 10 or y < 10 or x + w > frame.shape[1] - 10 or y + h > frame.shape[0] - 10:
                    continue
                
                confidence = min(100, (area / self.max_area) * 80 + 20)  # Color detection is often reliable
                
                detections.append({
                    'x': x, 'y': y, 'w': w, 'h': h, 
                    'confidence': confidence,
                    'method': 'color'
                })
        
        return detections
    
    def detect_by_blobs(self, frame):
        """Enhanced blob detection"""
        detections = []
        
        # Convert to grayscale and enhance
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        
        # Enhance contrast
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
        enhanced = clahe.apply(gray)
        
        # Detect blobs
        keypoints = self.blob_detector.detect(enhanced)
        
        for kp in keypoints:
            x, y = kp.pt
            size = kp.size
            
            # Convert keypoint to bounding box
            half_size = size / 2
            bbox_x = int(x - half_size)
            bbox_y = int(y - half_size)
            bbox_w = int(size)
            bbox_h = int(size)
            
            # Check if it's a reasonable size
            area = size * size
            if self.min_area < area < self.max_area:
                confidence = min(100, (size / 80) * 60 + 40)  # Size-based confidence
                
                detections.append({
                    'x': bbox_x, 'y': bbox_y, 'w': bbox_w, 'h': bbox_h,
                    'confidence': confidence,
                    'method': 'blob'
                })
        
        return detections
    
    def remove_overlaps(self, detections):
        """Simple overlap removal - keep the one with highest confidence"""
        if not detections:
            return []
        
        # Sort by confidence (highest first)
        detections.sort(key=lambda x: x['confidence'], reverse=True)
        
        filtered = []
        
        for detection in detections:
            # Check if this detection overlaps significantly with any already accepted detection
            is_duplicate = False
            
            for accepted in filtered:
                # Calculate overlap
                x1, y1, w1, h1 = detection['x'], detection['y'], detection['w'], detection['h']
                x2, y2, w2, h2 = accepted['x'], accepted['y'], accepted['w'], accepted['h']
                
                # Calculate centers
                center1 = (x1 + w1/2, y1 + h1/2)
                center2 = (x2 + w2/2, y2 + h2/2)
                
                # Calculate distance between centers
                distance = math.sqrt((center1[0] - center2[0])**2 + (center1[1] - center2[1])**2)
                
                # If centers are too close, consider it a duplicate
                min_distance = min(w1, h1, w2, h2) * 0.5  # Minimum distance based on size
                
                if distance < min_distance:
                    is_duplicate = True
                    break
            
            if not is_duplicate:
                filtered.append(detection)
        
        return filtered

class BeeSwarmApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Bee Swarm Control Panel")
        self.root.geometry("1200x700")

        self.video_path = None
        self.cap = None
        self.frame = None
        self.running = False

        self.bee_detector = BeeDetector()
        self.bees = []  # Artık Bee objeleri içeriyor
        self.leader_bee = None  # Lider arı referansı

        self.bee_thumbnails = []  # Sağdaki paneldeki arı widget referansları
        self.leader_frame = None  # Lider arıyı gösteren çerçeve referansı

        self.is_swarm_active = False
        self.simulation_active = False

        # NEW: Background management
        self.current_background = None
        self.plain_background_color = (50, 50, 50)  # Dark gray background for simulation
        
        # NEW: Obstacle management -> changed to terrain management
        self.terrain_enabled = False  # Will be enabled when swarm starts

        self.left_panel = tk.Frame(self.root, width=900, height=600, bg="red")
        self.left_panel.pack(side="left", fill="both", expand=False)
        self.left_panel.pack_propagate(False)

        self.control_panel = tk.Frame(self.left_panel, height=100, bg="lightgray")
        self.control_panel.pack(side="top", fill="x")

        self.video_canvas = tk.Canvas(self.left_panel, width=900, height=600, bg="black", highlightthickness=0)
        self.video_canvas.pack(side="top", fill="both", expand=True)

        self.right_panel = tk.Frame(self.root, width=300, height=700, bg="blue")
        self.right_panel.pack(side="right", fill="both", expand=False)
        self.right_panel.pack_propagate(False)

        self.right_top = tk.Frame(self.right_panel, height=400, bg="lightblue")
        self.right_top.pack(side="top", fill="both", expand=True)
        self.right_top.pack_propagate(False)

        self.right_bottom_panel = tk.Frame(self.right_panel, height=300, bg="#d9d9d9")
        self.right_bottom_panel.pack(side="bottom", fill="both", expand=True)
        self.right_bottom_panel.pack_propagate(False)

        self.create_right_bottom_panel()
        self.create_bee_display(self.right_top)

        tk.Button(self.control_panel, text="Load Video", command=self.load_video).pack(side="left", padx=5, pady=5)
        tk.Button(self.control_panel, text="Play", command=self.play_video).pack(side="left", padx=5, pady=5)
        tk.Button(self.control_panel, text="Stop", command=self.stop_video).pack(side="left", padx=5, pady=5)
        tk.Button(self.control_panel, text="Extract", command=self.extract_frames).pack(side="left", padx=5, pady=5)
        tk.Button(self.control_panel, text="Detect", command=self.detect_bees).pack(side="left", padx=5, pady=5)
        tk.Button(self.control_panel, text="Start Swarm", command=self.start_swarm).pack(side="left", padx=5, pady=5)
        tk.Button(self.control_panel, text="Stop Swarm", command=self.stop_swarm).pack(side="left", padx=5, pady=5)

        self.pressed_keys = set()
        self.root.bind("<KeyPress>", self.on_key_press)
        self.root.bind("<KeyRelease>", self.on_key_release)
        
        # Tuş kontrolünü başlat
        self.poll_keys()

        # Make sure the root window can receive focus for key events
        self.root.focus_set()

    def get_ground_height(self, x, y):
        """Calculate ground height at given position using mountain peaks"""
        # Convert to terrain coordinates if needed
        terrain_x = max(0, min(x, 900))
        terrain_y = max(0, min(y, 600))
        
        # Create two round mountain peaks in the center area
        # Mountain 1: Left-center, round shape
        mountain1_height = 60 * math.exp(-((terrain_x - 150) ** 2 + (terrain_y - 500) ** 2) / (2 * 2450))
        
        # Mountain 2: Right-center, round shape  
        mountain2_height = 55 * math.exp(-((terrain_x - 450) ** 2 + (terrain_y - 500) ** 2) / (2 * 2000))
        
        # Combine mountains for overlapping effect
        total_height = mountain1_height + mountain2_height
        
        return total_height

    def create_plain_background(self, width, height):
        """Create a plain colored background for simulation with mountain terrain"""
        background = np.full((height, width, 3), self.plain_background_color, dtype=np.uint8)
        
        # Clear old obstacles - we're using terrain now
        self.obstacles = []
        
        # Draw terrain with height-based coloring
        max_height = 80  # Maximum possible mountain height
        
        # Draw terrain in patches for performance (every 5 pixels)
        for x in range(0, width, 5):
            for y in range(0, height, 5):
                ground_height = self.get_ground_height(x, y)
                
                # Normalize height (0.0 to 1.0)
                height_ratio = min(1.0, ground_height / max_height)
                
                # Color gradient: dark gray (low) -> brown (mid) -> white (peaks)
                if height_ratio < 0.1:
                    # Very low areas - keep dark
                    color = self.plain_background_color
                else:
                    # Mountain areas - gradient from brown to light gray/white
                    r = int(80 + height_ratio * 100)   # Brown to light
                    g = int(60 + height_ratio * 80)    # Brown to light
                    b = int(40 + height_ratio * 60)    # Brown to light
                    color = (min(255, b), min(255, g), min(255, r))  # BGR format for OpenCV
                
                # Draw terrain patch
                cv2.rectangle(background, (x, y), (x + 5, y + 5), color, -1)
        
        # Add contour lines for better mountain visualization
        self.draw_contour_lines(background, width, height)
        
        return background

    def draw_contour_lines(self, background, width, height):
        """Draw contour lines on mountains for better depth visualization"""
        contour_levels = [15, 30, 45]  # Heights at which to draw contour lines
        
        for level in contour_levels:
            contour_color = (100, 100, 100)  # Gray contour lines
            
            # Sample points along contours
            for x in range(0, width, 10):
                for y in range(0, height, 10):
                    current_height = self.get_ground_height(x, y)
                    
                    # Check if this point is near a contour level
                    if abs(current_height - level) < 3:
                        cv2.circle(background, (x, y), 1, contour_color, -1)

    def check_terrain_collision(self, x, y, z, bee_size=20):
        """Check if bee collides with mountain terrain"""
        ground_height = self.get_ground_height(x, y)
        bee_bottom_altitude = z - bee_size // 4  # Bee's lowest point
        
        # If bee's bottom is below ground level, there's a collision
        if bee_bottom_altitude < ground_height:
            return True, ground_height
        
        return False, ground_height

    def resolve_terrain_collision(self, bee, required_ground_height):
        """Resolve terrain collision by stopping movement and adjusting altitude"""
        # Calculate minimum safe altitude
        safe_altitude = required_ground_height + bee.size // 4 + 2
        
        # Stop horizontal movement if bee is too low
        if bee.z < safe_altitude:
            bee.vx *= 0.3  # Drastically reduce speed but don't stop completely
            bee.vy *= 0.3
            
            # If bee is really stuck, force it to minimum safe height
            if bee.z < required_ground_height:
                bee.z = safe_altitude
                bee.vz = 0
        
        # For leader bee, also reduce angular velocity when hitting terrain
        if bee.is_leader:
            bee.angle_speed *= 0.7

    def detect_bees(self):
        """FIXED: Properly display detection rectangles and update panel"""
        if self.frame is None:
            messagebox.showwarning("Warning", "No frame loaded! Please load a video first.")
            return

        # Use the bee detector to find bees
        detections = self.bee_detector.detect_objects(self.frame)
        
        # Clear existing bees
        self.bees.clear()
        self.leader_bee = None
        
        # Get frame dimensions
        frame_height, frame_width = self.frame.shape[:2]
        
        # Create Bee objects from detections
        bee_id = 1
        valid_detections = []
        
        for detection in detections:
            # Validate bounding box coordinates
            x = max(0, detection['x'])
            y = max(0, detection['y'])
            w = detection['w']
            h = detection['h']
            
            # Ensure the bounding box is within frame bounds
            x = max(0, min(x, frame_width - 1))
            y = max(0, min(y, frame_height - 1))
            x2 = min(x + w, frame_width)
            y2 = min(y + h, frame_height)
            
            # Recalculate width and height after bounds checking
            w = x2 - x
            h = y2 - y
            
            # Skip if the crop area is too small or invalid
            if w <= 0 or h <= 0 or w < 5 or h < 5:
                print(f"Skipping invalid detection: x={x}, y={y}, w={w}, h={h}")
                continue
            
            # Extract crop image for the bee
            try:
                crop_img = self.frame[y:y2, x:x2]
                
                # Verify the crop is not empty
                if crop_img is None or crop_img.size == 0:
                    print(f"Empty crop image for detection at ({x}, {y}, {w}, {h})")
                    crop_img = None
                
            except Exception as e:
                print(f"Error cropping image: {e}")
                crop_img = None
            
            # Calculate center coordinates
            center_x = x + w // 2
            center_y = y + h // 2
            
            bee = Bee(center_x, center_y, bee_id, crop_img)
            self.bees.append(bee)
            
            # Store valid detection for drawing
            valid_detections.append({
                'x': x, 'y': y, 'w': w, 'h': h,
                'confidence': detection['confidence']
            })
            
            bee_id += 1
        
        # FIRST: Update the bee panel
        self.update_bee_panel()
        
        # THEN: Show the detected bees on the frame with rectangles
        frame_with_detections = self.frame.copy()
        for detection in valid_detections:
            x, y, w, h = detection['x'], detection['y'], detection['w'], detection['h']
            # Draw green rectangle around detected bee
            cv2.rectangle(frame_with_detections, (x, y), (x + w, y + h), (0, 255, 0), 2)
            # Draw confidence text
            cv2.putText(frame_with_detections, f"Conf: {detection['confidence']:.1f}", 
                    (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 1)
            # Draw bee ID text
            cv2.putText(frame_with_detections, f"ID: {valid_detections.index(detection) + 1}", 
                    (x, y + h + 20), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 0, 0), 1)
        
        # Display the frame with detection rectangles
        self.display_frame(frame_with_detections)
        
        messagebox.showinfo("Detection Complete", f"Detected {len(self.bees)} bees!\nCheck the right panel to select a leader.")

    def on_key_press(self, event):
        self.pressed_keys.add(event.keysym)
    
    def on_key_release(self, event):
        self.pressed_keys.discard(event.keysym)
   
    def poll_keys(self):
        if self.leader_bee and self.is_swarm_active:
            # Rotation controls
            if 'a' in self.pressed_keys or '4' in self.pressed_keys:
                self.leader_bee.apply_rotation(-1)
            if 'd' in self.pressed_keys or '6' in self.pressed_keys:
                self.leader_bee.apply_rotation(1)
            
            # Forward movement
            if 'w' in self.pressed_keys or '8' in self.pressed_keys:
                self.leader_bee.apply_forward_movement()
            
            # NEW: Vertical movement (Z-axis)
            if '5' in self.pressed_keys:
                self.leader_bee.apply_vertical_movement(1)  # Move up
            if '2' in self.pressed_keys:
                self.leader_bee.apply_vertical_movement(-1)  # Move down
            
            # Stop all movement (emergency brake)
            if 's' in self.pressed_keys or 'space' in self.pressed_keys:
                self.stop_leader_movement()

        self.root.after(30, self.poll_keys)
    
    def create_right_bottom_panel(self):
        label = tk.Label(self.right_bottom_panel, text="Lider Arı Kontrol", bg="#d9d9d9", font=("Arial", 12, "bold"))
        label.grid(row=0, column=0, columnspan=3, pady=(10, 5))

        # NEW: Updated controls info for 3D movement
        info_label = tk.Label(self.right_bottom_panel, text="3D Kontroller:", 
                             bg="#d9d9d9", font=("Arial", 10, "bold"), justify="left")
        info_label.grid(row=1, column=0, columnspan=3, pady=5)

        # NEW: 3x3 Grid layout for 3D controls
        # Top row - Vertical up
        move_up_btn = tk.Button(self.right_bottom_panel, text="5\n⬆️ Yüksel", width=8, height=2, 
                               command=lambda: self.leader_bee and self.leader_bee.apply_vertical_movement(1),
                               bg="#e6f3ff", font=("Arial", 8, "bold"))
        move_up_btn.grid(row=2, column=1, padx=2, pady=2)

        # Middle row - Horizontal movement and forward
        turn_left_btn = tk.Button(self.right_bottom_panel, text="4\n⬅️ Sol", width=8, height=2, 
                                 command=lambda: self.leader_bee and self.leader_bee.apply_rotation(-1),
                                 bg="#fff2e6", font=("Arial", 8))
        move_forward_btn = tk.Button(self.right_bottom_panel, text="8\n⬆️ İleri", width=8, height=2, 
                                    command=lambda: self.leader_bee and self.leader_bee.apply_forward_movement(),
                                    bg="#e6ffe6", font=("Arial", 8, "bold"))
        turn_right_btn = tk.Button(self.right_bottom_panel, text="6\n➡️ Sağ", width=8, height=2, 
                                  command=lambda: self.leader_bee and self.leader_bee.apply_rotation(1),
                                  bg="#fff2e6", font=("Arial", 8))

        turn_left_btn.grid(row=3, column=0, padx=2, pady=2)
        move_forward_btn.grid(row=3, column=1, padx=2, pady=2)
        turn_right_btn.grid(row=3, column=2, padx=2, pady=2)

        # Bottom row - Vertical down
        move_down_btn = tk.Button(self.right_bottom_panel, text="2\n⬇️ Alçal", width=8, height=2, 
                                 command=lambda: self.leader_bee and self.leader_bee.apply_vertical_movement(-1),
                                 bg="#ffe6e6", font=("Arial", 8, "bold"))
        move_down_btn.grid(row=4, column=1, padx=2, pady=2)

        # Emergency stop button (spans full width)
        stop_btn = tk.Button(self.right_bottom_panel, text="⏹️ ACİL DURDUR", width=25, height=2, 
                            command=self.stop_leader_movement, bg="#ff9999", font=("Arial", 9, "bold"))
        stop_btn.grid(row=5, column=0, columnspan=3, pady=(10, 5))

        # NEW: Altitude display
        self.altitude_label = tk.Label(self.right_bottom_panel, text="Yükseklik: --", 
                                      bg="#d9d9d9", font=("Arial", 9), justify="center")
        self.altitude_label.grid(row=6, column=0, columnspan=3, pady=5)

    def create_bee_display(self, parent):
        """FIXED: Create scrollable bee display with proper canvas_window reference"""
        bee_frame = ttk.LabelFrame(parent, text="Detected Bees", width=320)
        bee_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        bee_frame.pack_propagate(False)

        canvas_frame = ttk.Frame(bee_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Create canvas with explicit height to ensure scrolling works
        self.bee_canvas = tk.Canvas(canvas_frame, width=280, height=350, bg="white")
        scrollbar = ttk.Scrollbar(canvas_frame, orient="vertical", command=self.bee_canvas.yview)
        self.bee_scrollable_frame = ttk.Frame(self.bee_canvas)

        # CRITICAL: Store canvas_window reference as instance variable
        self.canvas_window = self.bee_canvas.create_window((0, 0), window=self.bee_scrollable_frame, anchor="nw")
        
        self.bee_scrollable_frame.bind(
            "<Configure>",
            lambda e: self.bee_canvas.configure(scrollregion=self.bee_canvas.bbox("all"))
        )

        self.bee_canvas.configure(yscrollcommand=scrollbar.set)

        # Pack canvas and scrollbar
        self.bee_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # IMPORTANT: Enable mouse wheel scrolling
        def on_mousewheel(event):
            self.bee_canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")
        
        # Bind mouse wheel to canvas and its parent for better compatibility
        self.bee_canvas.bind("<MouseWheel>", on_mousewheel)  # Windows
        self.bee_canvas.bind("<Button-4>", lambda e: self.bee_canvas.yview_scroll(-1, "units"))  # Linux
        self.bee_canvas.bind("<Button-5>", lambda e: self.bee_canvas.yview_scroll(1, "units"))   # Linux
        
        # Make sure canvas can receive focus for scrolling
        self.bee_canvas.bind("<Button-1>", lambda e: self.bee_canvas.focus_set())

        self.bee_thumbnails = []

    def load_video(self):
        self.video_path = filedialog.askopenfilename(filetypes=[("Video files", "*.mp4 *.avi *.mov")])
        if self.video_path:
            self.cap = cv2.VideoCapture(self.video_path)
            ret, frame = self.cap.read()
            if ret:
                self.frame = frame
                self.display_frame(frame)

    def play_video(self):
        if self.cap:
            self.running = True
            self.update_video()

    def stop_video(self):
        self.running = False

    def update_video(self):
        if self.cap and self.running:
            ret, frame = self.cap.read()
            if ret:
                self.frame = frame
                # Eğer swarm aktif değilse video frame göster
                if not self.is_swarm_active:
                    self.display_frame(frame)
                self.root.after(30, self.update_video)
            else:
                self.cap.set(cv2.CAP_PROP_POS_FRAMES, 0)

    def display_frame(self, frame):
        if self.is_swarm_active and self.bees:
            frame = Bee.draw_bees_on_frame(frame.copy(), self.bees, self)

        # Canvas'ın gerçek boyutunu al
        canvas_width = self.video_canvas.winfo_width() or 900
        canvas_height = self.video_canvas.winfo_height() or 600

        # Video karesinin boyutları
        frame_height, frame_width = frame.shape[:2]

        # Uygun ölçekleme faktörü
        scale = min(canvas_width / frame_width, canvas_height / frame_height)
        new_width = int(frame_width * scale)
        new_height = int(frame_height * scale)

        # Boyutlandır ve dönüştür
        resized_frame = cv2.resize(frame, (new_width, new_height))
        img = cv2.cvtColor(resized_frame, cv2.COLOR_BGR2RGB)
        img_pil = Image.fromarray(img)
        imgtk = ImageTk.PhotoImage(image=img_pil)

        # Canvas'ı temizle ve görüntüyü ortala
        self.video_canvas.delete("all")
        x_offset = (canvas_width - new_width) // 2
        y_offset = (canvas_height - new_height) // 2
        self.video_canvas.create_image(x_offset, y_offset, anchor="nw", image=imgtk)
        self.video_canvas.imgtk = imgtk

    def extract_frames(self):
        if self.frame is None:
            messagebox.showwarning("Warning", "No frame to extract!")
            return

        # Burada sadece arıların pozisyonlarına göre çember çiziyoruz, hareket yok
        frame_copy = self.frame.copy()
        frame_with_bees = Bee.draw_bees_on_frame(frame_copy, self.bees, self)
        self.display_frame(frame_with_bees)

        # Hareketi başlatmıyoruz
        self.simulation_active = False
        self.is_swarm_active = False
        print("Extract: Bees highlighted with circles.")

    def set_leader(self, bee):
        # Önceki lider varsa onu eski haline getir
        if self.leader_bee is not None:
            self.leader_bee.set_as_leader(False)

        self.leader_bee = bee
        bee.set_as_leader(True)

        # Paneldeki lider çerçevesini güncelle
        self.update_bee_panel()

    def update_scroll_region(self):
        """Helper method to safely update scroll region"""
        try:
            self.bee_scrollable_frame.update_idletasks()
            self.bee_canvas.configure(scrollregion=self.bee_canvas.bbox("all"))
            
            # Safely handle canvas_window width if it exists
            if hasattr(self, 'canvas_window') and self.canvas_window:
                canvas_width = self.bee_canvas.winfo_width()
                if canvas_width > 1:  # Only if canvas has been rendered
                    self.bee_canvas.itemconfig(self.canvas_window, width=canvas_width-20)  # Leave space for scrollbar
        except Exception as e:
            print(f"Error updating scroll region: {e}")

    def update_bee_panel(self):
        """FIXED: Ensure all bees are displayed with safe canvas_window handling"""
        # Clear the panel
        for widget in self.bee_scrollable_frame.winfo_children():
            widget.destroy()
        self.bee_thumbnails.clear()

        # Sort bees with leader first
        bees_sorted = [self.leader_bee] + [b for b in self.bees if b != self.leader_bee] if self.leader_bee else self.bees

        for i, bee in enumerate(bees_sorted):
            # Create frame for each bee
            frame = tk.Frame(self.bee_scrollable_frame, bd=2, relief="solid", bg="white")
            frame.pack(fill="x", pady=2, padx=2)

            # Red border for leader bee
            if bee == self.leader_bee:
                frame.config(highlightbackground="red", highlightcolor="red", highlightthickness=3, bg="#ffe6e6")
            else:
                frame.config(highlightthickness=1, highlightbackground="gray", bg="white")

            # Prepare the image
            try:
                if bee.crop_img is not None and bee.crop_img.size > 0:
                    # Verify the image has valid dimensions
                    if len(bee.crop_img.shape) == 3 and bee.crop_img.shape[0] > 0 and bee.crop_img.shape[1] > 0:
                        crop_rgb = cv2.cvtColor(bee.crop_img, cv2.COLOR_BGR2RGB)
                        img_pil = Image.fromarray(crop_rgb).resize((50, 50), Image.Resampling.LANCZOS)
                    else:
                        # Invalid image dimensions, use placeholder
                        img_pil = Image.new("RGB", (50, 50), color=(200, 200, 200))
                else:
                    # No crop image or empty image, use placeholder
                    img_pil = Image.new("RGB", (50, 50), color=(200, 200, 200))
            except Exception as e:
                print(f"Error processing bee image for ID {bee.id}: {e}")
                # Use placeholder on any error
                img_pil = Image.new("RGB", (50, 50), color=(200, 200, 200))

            imgtk = ImageTk.PhotoImage(image=img_pil)
            bee._thumb_imgtk = imgtk  # Keep reference to prevent garbage collection

            # Image label
            img_label = tk.Label(frame, image=imgtk, bg=frame.cget("bg"))
            img_label.pack(side="left", padx=3, pady=3)

            # Info frame for text
            info_frame = tk.Frame(frame, bg=frame.cget("bg"))
            info_frame.pack(side="left", fill="both", expand=True, padx=3)

            # ID and position info with better formatting
            status_text = "🔴 LEADER" if bee.is_leader else "⚪ Follower"
            id_label = tk.Label(info_frame, text=f"Bee ID: {bee.id}", 
                            bg=info_frame.cget("bg"), font=("Arial", 9, "bold"))
            id_label.pack(anchor="w")
            
            status_label = tk.Label(info_frame, text=status_text, 
                                bg=info_frame.cget("bg"), font=("Arial", 8))
            status_label.pack(anchor="w")
            
            # NEW: Include Z position in position display
            pos_label = tk.Label(info_frame, text=f"Pos: ({int(bee.x)}, {int(bee.y)}, {int(bee.z)})", 
                                bg=info_frame.cget("bg"), font=("Arial", 8))
            pos_label.pack(anchor="w")

            # Click handler for leader selection
            def on_click(event, selected_bee=bee):
                self.set_leader(selected_bee)
                print(f"Bee {selected_bee.id} selected as leader")

            # Bind click event to all widgets in the frame
            for widget in [frame, img_label, info_frame, id_label, status_label, pos_label]:
                widget.bind("<Button-1>", on_click)
                # Change cursor to hand pointer when hovering
                widget.bind("<Enter>", lambda e, w=widget: w.config(cursor="hand2"))
                widget.bind("<Leave>", lambda e, w=widget: w.config(cursor=""))

            self.bee_thumbnails.append(frame)
        
        # CRITICAL: Update scroll region after adding all bees
        self.root.after(10, self.update_scroll_region)  # Delay to ensure widgets are rendered

                
    def start_swarm(self):
        if not self.bees:
            messagebox.showwarning("Warning", "Detect bees first before starting swarm!")
            return
            
        # Eğer lider yoksa ilk arıyı lider yap
        if self.leader_bee is None:
            self.set_leader(self.bees[0])
            
        self.simulation_active = True
        self.is_swarm_active = True
        self.terrain_enabled = True  # Enable terrain collision detection

        # NEW: Create plain background with mountain terrain for simulation
        if self.frame is not None:
            height, width = self.frame.shape[:2]
            self.current_background = self.create_plain_background(width, height)
        else:
            # Default size if no frame loaded
            self.current_background = self.create_plain_background(900, 600)

        if self.leader_bee:
            print(f"Swarm started. Leader Bee ID: {self.leader_bee.id}")
        else:
            print("Swarm started. No leader bee assigned.")
        
        # Make sure window can receive key events
        self.root.focus_set()
        
        self.update_swarm()

    def stop_swarm(self):
        self.is_swarm_active = False
        self.current_background = None
        print("Swarm stopped.")
        # Swarm durduğunda son frame'i göster
        if self.frame is not None:
            self.display_frame(self.frame)

    def update_swarm(self):
        if not self.is_swarm_active:
            return
            
        if not self.bees:
            # Continue the loop even if no bees to keep keyboard responsive
            self.root.after(33, self.update_swarm)
            return

        # Use plain background during simulation
        if self.current_background is not None:
            frame = self.current_background.copy()
        else:
            # Fallback to original frame if background not set
            frame = self.frame.copy() if self.frame is not None else np.zeros((600, 900, 3), dtype=np.uint8)

        # Update all bees
        for bee in self.bees:
            # Store previous position
            prev_x, prev_y, prev_z = bee.x, bee.y, bee.z
            
            bee.update_position(self.leader_bee)
            
            # Check collision with terrain (mountains)
            terrain_collision, ground_height = self.check_terrain_collision(bee.x, bee.y, bee.z, bee.size)
            if terrain_collision:
                # Restore previous position and resolve terrain collision
                bee.x, bee.y, bee.z = prev_x, prev_y, prev_z
                self.resolve_terrain_collision(bee, ground_height)
            
            # Keep bees in bounds using frame dimensions
            if frame is not None:
                height, width = frame.shape[:2]
                bee.x = max(30, min(width - 30, bee.x))
                bee.y = max(30, min(height - 30, bee.y))

        # NEW: Update altitude display for leader bee
        if self.leader_bee:
            self.altitude_label.config(text=f"Lider Yükseklik: {int(self.leader_bee.z)}")

        frame = Bee.draw_bees_on_frame(frame, self.bees, self)
        self.display_frame(frame)

        # IMPORTANT: Continue the loop while swarm is active
        if self.is_swarm_active:
            self.root.after(33, self.update_swarm)

    def get_leader_bee(self):
        for bee in self.bees:
            if bee.is_leader:
                return bee
        return None

    def stop_leader_movement(self):
        if self.leader_bee:
            # Emergency stop - reset all movement including Z-axis
            self.leader_bee.vx = 0
            self.leader_bee.vy = 0
            self.leader_bee.vz = 0  # NEW: Also stop vertical movement
            self.leader_bee.angle_speed = 0
            print("Lider acil durdu - tüm hareket (3D) sıfırlandı")

if __name__ == "__main__":
    root = tk.Tk()
    app = BeeSwarmApp(root)
    root.mainloop()
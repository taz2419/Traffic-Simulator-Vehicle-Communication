import numpy as np
from random import randint
from .vehicle import Vehicle, Bus

class VehicleGenerator:
    def __init__(self, config={}):
        # Set default configurations
        self.set_default_config()

        # Update configurations
        for attr, val in config.items():
            setattr(self, attr, val)

        # Calculate properties
        self.init_properties()

    def set_default_config(self):
        """Set default configuration"""
        self.vehicle_rate = 10 #
        self.vehicles = [
            (1, {}) #
        ]
        self.last_added_time = 0 #

    def init_properties(self):
        self.upcoming_vehicle = self.generate_vehicle()

    def generate_vehicle(self, simulation=None):
        """Returns a random vehicle instance based on weighted choice"""
        total = sum(pair[0] for pair in self.vehicles) #
        r = randint(1, total) #
        
        for (weight, config) in self.vehicles:
            r -= weight #
            if r <= 0: #
                # Check if a specific class is requested in the config
                vehicle_class = config.get('class', Vehicle)
                # Create a clean config without the 'class' key
                clean_config = {k: v for k, v in config.items() if k != 'class'}
                
                # Handle dynamic path generation
                if 'path_generator' in clean_config and callable(clean_config['path_generator']):
                    # Call the path generator function now (at spawn time)
                    clean_config['path'] = clean_config.pop('path_generator')()
                
                # Pass the clean config to the chosen class (Vehicle or Bus)
                return vehicle_class(clean_config)
        
        # Fallback in case loop doesn't return (shouldn't happen with correct logic)
        return Vehicle({})

    def update(self, simulation):
        
        if simulation.t - self.last_added_time >= 60 / self.vehicle_rate: #
            print('adding vehicle') #
            
            segment = simulation.segments[self.upcoming_vehicle.path[0]] #
            
            # Check for space to avoid spawning inside another vehicle
            if len(segment.vehicles) == 0\
               or simulation.vehicles[segment.vehicles[-1]].x > self.upcoming_vehicle.s0 + self.upcoming_vehicle.l:
                
                simulation.add_vehicle(self.upcoming_vehicle) #
                self.last_added_time = simulation.t #
            
            self.upcoming_vehicle = self.generate_vehicle(simulation)
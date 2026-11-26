import sdl2
import json
import ctypes


controllerInfo = {
    "GUID": 1000
    }

n64UIMapDefault = {
    "A": "B",
    "B": "A", 
    "X": "C-LEFT", 
    "Y": "C-DOWN", 
    "START": "C-UP",
    "BACK": "C-RIGHT", 
    "LEFTSHOULDER": "L", 
    "RIGHTSHOULDER": "R", 
    "DPUP": "D-UP", 
    "DPDOWN": "D-DOWN", 
    "DPLEFT": "D-LEFT",
    "DPRIGHT": "D-RIGHT",
    "GUIDE": "START",
    "Z": "Z"
}

# guid, generic bs n64, a:b,b:a,x:

# Duck's n64 profile
n64DefaultProfile = { 
    "originalControllerType": "Standard", # will be registered as a standard later, this would be the initial discovery type
    "controllerType": None, # Running - in program - controller type. [Standard | Generic]
    "name": "some bs n64",
    "sdlMap": {
        "raw": None,
        "parsed": {}
        },
    "uiLayout": "n64",    
    "uiMap": n64UIMapDefault,
    "controllers": ['guidslist']
}

profiles = [
    n64DefaultProfile
    ]

# ---------------------------------------------------------------------------

class Mapping:
    def __init__(self) -> None:
        
        pass

class Profile:
    def __init__(self) -> None:
        # Get buttonName list and pre-populate for default
        self.uiMap = {}
        pass
    
    def setProfileName(self, name):
        self.name = name
        
    def setControllerMap(self, map):
        self.uiMap = map
        pass
        

        
        

def createProfile(): pass

# ---------------------- NOTES -----------------------------------------------------------

# if a sdl.standardController it will have buttons pre-mapped to (approx.) xbox layout
# Joystick will not. therefore no default map will exist for it

# If we want to ui map buttons for generic and standard controller, we either need to:
# A. manually map joystick and standard (read as raw joystick) events (a:b, h0.1:DPUP,...)
# - or -
# B. Register the joystick as a gamecontroller and manually map the XInput style to ui ( { "A": "B" })
# really we still need to manually map to ui
# In other words, we need to unify the reading method so we can map consistently

# I feel we should use (B) that way there is a best close guess for the controller. This also allows us to map the Z analog
# otherwise each button will need to be manually mapped (by user) and i don't think the Z can be mapped as a button

# ----------------

# UIMapping will happen based on the GameController XInput reading and be mapped to the UI::

# Standard:
# [SDL] ---> [XInput/GameController] ---> [UI display mapping]
# ps5 - 'Cross' (Physical btn pressed) :: ['a:b1'] (SDL) ---> ['A'] (XInput) ---> ['A': 'Cross'] (UI Display Mapping)

# Generic
# first mapped and fed to SDL to upgrade it to a standard
# generic1 - 'C-Down' (Physical btn pressed) :: ['y:b3'] (SDL) ---> ['Y'] (XInput) ---> ['Y': 'C-Down'] (UI Display Mapping)

# ------------------

# Flow
# Brand new controller:
#   Default profile is created
#       A. (XInput/Standard/GameController)
#           1. Controller details stored
#           2. UIMap that matches the XInput bindings is created
#       B. Generic
#           1. Controller Details stored
#           2. A dialog/button/other is presented to:
#               a. Select controller layout (n64, xbox, etc)
#               b. A closest guess sdl (XInput) binding is made to fit the selected layout
#               c. UIMap that matches the XInput bindings is created
#               d. Generic controller is registered as a Standard controller
#           3. User can proceed with manual custom ui mapping 
#               Note: b. should help prevent mapping the entire controller as well as provide specifics like 'Z' binding. Z binding needs a 'treat as button' button

# --------------------------------------

# random idea (have an 'export mapping' for xbox style controllers)

# --------------- TODO ---------------------

# for now i will uiMap the XInput controls for my ps5

# ------------------- Profile Code ---------------------------

def mapFirstController():
    index = 0
    joy = sdl2.SDL_JoystickOpen(index)
    sdlMap = {}
    name = "Controller 1000"
    guid = ""
   
    isStandardController = False
   
    if sdl2.SDL_IsGameController(index):
        isStandardController = True
        gController = sdl2.SDL_GameControllerOpen(index)
        
        # sdl maps only exist for GamecONTROLLERS
        sdlMap["raw"] = parseSDLMap(gController)
        sdlMap["parsed"] = parse_mapping_string(sdlMap["raw"])
        # sdlMap is now a dict that contains the driver bindings.
        # {
        # "guid": guid,
        # "name": name,
        # "platform": platform,
        # "bindings": bindings,
        # }

    else:
        # blah
        # isN64?
        
        # Open 'press button -> store mapping ui'
        

        print("non standard")
        pass
    
    guid = getJoystickGUID(joy)
    name = sdl2.SDL_JoystickName(joy).decode("utf-8", errors = "ignore")
    
    # Build ui map
    # Game controller will have default XBox inputs and can map directly to UI if using an xbox layout


#________--------------------------- MAPPING --------------------------------------------------------
# Temp read input method for remapping

def event_to_mapping_string(event):
  if event.type == sdl2.SDL_JOYBUTTONDOWN:
    return f"b{event.jbutton.button}"

  elif event.type == sdl2.SDL_JOYHATMOTION:
    # Ignore centered (0) or diagonal inputs when binding a single direction
    if event.jhat.value in (
        sdl2.SDL_HAT_UP,
        sdl2.SDL_HAT_RIGHT,
        sdl2.SDL_HAT_DOWN,
        sdl2.SDL_HAT_LEFT,
    ):
      return f"h{event.jhat.hat}.{event.jhat.value}"

  elif event.type == sdl2.SDL_JOYAXISMOTION:
    # Add a deadzone threshold so resting stick jitter doesn't trigger a bind
    if abs(event.jaxis.value) > 16000:
      return f"a{event.jaxis.axis}"

  return None


def build_mapping_string(joystick, bindings_dict):
    # 1. Get the hardware GUID as a 32-character hex string
    # guid = sdl2.SDL_JoystickGetGUID(joystick)
    # guid_buf = ctypes.create_string_buffer(33)
    # sdl2.SDL_JoystickGetGUIDString(guid, guid_buf, 33)
    # guid_str = guid_buf.value.decode("utf-8")
    guild_str = getJoystickGUID(joystick)

  # 2. Get controller name (strip commas so they don't break the CSV format)
    raw_name = sdl2.SDL_JoystickName(joystick)
    name_str = (
        raw_name.decode("utf-8").replace(",", "")
        if raw_name
        else "Custom Controller"
    )

  # 3. Format bindings (e.g., {"a": "b0", "dpup": "h0.1", "leftx": "a0"})
    binding_parts = [
        f"{target}:{source}" for target, source in bindings_dict.items()
    ]

    # 4. Append the current OS platform
    platform_str = sdl2.SDL_GetPlatform().decode("utf-8")
    binding_parts.append(f"platform:{platform_str}")

    return f"{guid_str},{name_str}," + ",".join(binding_parts) + ","


# Usage Example:
# mapping = build_mapping_string(joystick, {"a": "b0", "b": "b1", "dpup": "h0.1"})
# sdl2.SDL_GameControllerAddMapping(mapping.encode("utf-8"))

def parse_mapping_string(mapping_str) -> dict:
    parts = [p for p in mapping_str.strip().split(",") if p]

    guid = parts[0]
    name = parts[1]
    bindings = {}
    platform = None

    for item in parts[2:]:
        if ":" not in item:
            continue
    target, source = item.split(":", 1)

    if target == "platform":
        platform = source
    else:
        bindings[target] = source

    return {
        "guid": guid,
        "name": name,
        "platform": platform,
        "bindings": bindings,
    }
        

# Helpers -----------------------------------------------------------------------
        


          
# Only GameController
def parseSDLMap(controller) -> str:
    ptr = sdl2.SDL_GameControllerMapping(controller)
    raw_map = ""
    if ptr:
        raw_map = ctypes.cast(ptr, ctypes.c_char_p).value.decode("utf-8")
        sdl2.SDL_free(ptr)  # Required to avoid memory leaks!
        
    return raw_map

    # parsed = parse_mapping_string(raw_map)    


def getJoystickGUID(joystick) -> str:
    guid = sdl2.SDL_JoystickGetGUID(joystick)
    guid_buf = ctypes.create_string_buffer(33)
    sdl2.SDL_JoystickGetGUIDString(guid, guid_buf, 33)
    guid_str = guid_buf.value.decode("utf-8")
    return guid_str

def handleN64Z():
    weirdo = self.genericController
    if sdl2.SDL_JoystickNumAxes(weirdo) > 4:
        zPressed = sdl2.SDL_JoystickGetAxis(weirdo, 4) > 0
        if zPressed and not self.prevButtons.get("Z", False):
            self.buttonLabel.configure(text = "Last Button: Z")
        self.prevButtons["Z"] = isPressed

# --------------------------------------------------------------------------------------

# Convert raw joystick into gamecontroller with mappings
# This is internal SDL XBox style mappings. This shouldn't work for n64 (until Z binding is written)

def upgrade_joystick_to_controller(
    joystick, mapping_str, controllers_dict, joysticks_dict
):
  # 1. Register the new mapping in SDL's database
  res = sdl2.SDL_GameControllerAddMapping(mapping_str.encode("utf-8"))
  if res == -1:
    print(f"Mapping error: {sdl2.SDL_GetError().decode('utf-8')}")
    return None

  # 2. Get the persistent Instance ID of your currently open joystick
  target_id = sdl2.SDL_JoystickInstanceID(joystick)

  # 3. Find its current device_index (0 to SDL_NumJoysticks() - 1)
  device_index = -1
  for i in range(sdl2.SDL_NumJoysticks()):
    if sdl2.SDL_JoystickGetDeviceInstanceID(i) == target_id:
      device_index = i
      break

  if device_index == -1 or not sdl2.SDL_IsGameController(device_index):
    return None

  # 4. Close the standalone raw handle so reference counts stay clean
  if target_id in joysticks_dict:
    sdl2.SDL_JoystickClose(joysticks_dict.pop(target_id))

  # 5. Open as a GameController (this internally re-opens the underlying joystick)
  ctrl = sdl2.SDL_GameControllerOpen(device_index)
  if ctrl:
    controllers_dict[target_id] = ctrl
    joysticks_dict[target_id] = sdl2.SDL_GameControllerGetJoystick(ctrl)
    print(f"Upgraded Instance {target_id} to GameController!")

  return ctrl


# ------------------------------ Controller loop ------------------------------

def updateLoop(self): # Input polling loop
        event = sdl2.SDL_Event()
        while sdl2.SDL_PollEvent(ctypes.byref(event)) != 0:
            if event.type == sdl2.SDL_JOYDEVICEADDED and self.activeDevice is None:
                self.connectController()
            elif event.type == sdl2.SDL_JOYDEVICEREMOVED and event.jdevice.which == self.activeDevice:
                self.connectController()
                
def connectController(self): # Looks for detected controllers and connects first available. Accounts for whether the controller has standard mapping or is generic
    # self.closeActive()

    for i in range(sdl2.SDL_NumJoysticks()):
        if sdl2.SDL_IsGameController(i):
            self.standardController = sdl2.SDL_GameControllerOpen(i)
            gamepad = sdl2.SDL_GameControllerGetJoystick(self.standardController)
            self.activeDevice = sdl2.SDL_JoystickInstanceID(gamepad)
            name = sdl2.SDL_GameControllerName(self.standardController).decode("utf-8", errors = "ignore")
            self.statusLabel.configure(text = f"Connected (Standard): {name}")
            print("Active",self.standardContoller)
            return
        else:
            self.genericController = sdl2.SDL_JoystickOpen(i)
            self.activeDevice = sdl2.SDL_JoystickInstanceID(self.genericController)
            name = sdl2.SDL_JoystickName(self.genericController).decode("utf-8", errors = "ignore")
            self.statusLabel.configure(text = f"Connected (Generic): {name}")
            print("Active",self.activeDevice)
            return

    self.statusLabel.configure(text = "No Controller Detected")

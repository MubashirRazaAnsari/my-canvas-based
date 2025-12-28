from moviepy import VideoFileClip
print("Attributes of VideoFileClip:")
print([x for x in dir(VideoFileClip) if 'resiz' in x])

import moviepy.video.fx.all as vfx
print("\nvfx attributes:")
print([x for x in dir(vfx) if 'resiz' in x])

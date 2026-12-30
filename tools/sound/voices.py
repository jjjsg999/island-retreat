# voices.py: who speaks how. Each entry gives the blend of the voice model's voices, the language and the speed.
import os
def model():
    "the voice model. It works out how long each sound lasts, but keeps that to itself; the first run makes a copy that says so (needs the onnx package)"
    if not os.path.exists('kokoro-timed.onnx'):
        import onnx; from onnx import helper, TensorProto; m = onnx.load('kokoro-v1.0.onnx'); g = m.graph; long_ = '/encoder/Gather_output_0'; i = next(k for k, x in enumerate(g.node) if long_ in x.output)
        g.node.insert(i + 1, helper.make_node('Cast', [long_], ['duration'], name='dur_out', to=TensorProto.INT64)); g.output.append(helper.make_tensor_value_info('duration', TensorProto.INT64, ['n'])); onnx.save(m, 'kokoro-timed.onnx')
    from kokoro_onnx import Kokoro; return Kokoro('kokoro-timed.onnx', 'voices-v1.0.bin')
soft = lambda k: k.get_voice_style('af_heart') * .52 + k.get_voice_style('af_nicole') * .48   # Sayo's voice is a softer, slower blend: half of Hana's voice and half of a hushed one
calm = lambda k: k.get_voice_style('af_bella') * .55 + k.get_voice_style('af_nicole') * .45   # Grace: a warmer voice, hushed in the same manner
V = {'woman': lambda k: ('af_heart', 'en-us', .84), 'man': lambda k: ('am_michael', 'en-us', .86), 'sayo': lambda k: (soft(k), 'en-us', .80), 'grace': lambda k: (calm(k), 'en-us', .76), 'night': lambda k: (soft(k), 'en-us', .74)}

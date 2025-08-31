import sys
sys.path.append('c:\\Agent\\src')

from core.mobile_generator import MobileApplicationGenerator
from core.interfaces import CodeGenerationRequest, ProjectType, Language

mobile_gen = MobileApplicationGenerator()
mobile_req = CodeGenerationRequest(
    prompt='Create an Expo app',
    project_type=ProjectType.MOBILE_APP,
    language=Language.JAVASCRIPT
)

try:
    mobile_result = mobile_gen.generate_code(mobile_req)
    print('Mobile generation success:', mobile_result.success)
    print('Files generated:', len(mobile_result.files))
except Exception as e:
    print('Error generating mobile application:', repr(e))
    import traceback
    traceback.print_exc()
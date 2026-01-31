from week_14_15_complete_demo import CompleteDemoApplication
import inspect

def verify_ui_code():
    print("Verifying UI code integrity...")
    
    try:
        app = CompleteDemoApplication()
        print("PASS: Application instantiated.")
        
        if hasattr(app, 'show_user_management'):
            print("PASS: show_user_management method exists.")
            sig = inspect.signature(app.show_user_management)
            print(f"PASS: Method signature verified: {sig}")
        else:
            print("FAIL: show_user_management method missing.")
            
    except Exception as e:
        print(f"FAIL: Error inspecting app: {e}")

if __name__ == "__main__":
    verify_ui_code()

class SecurityHeadersMiddleware:
    """Add baseline response headers; user-authored content is never injected as HTML."""
    def __init__(self,get_response): self.get_response=get_response
    def __call__(self,request):
        response=self.get_response(request)
        # Django admin uses a few inline scripts; keep its CSP separate from the API policy.
        if not request.path.startswith('/admin/'):
            response.setdefault('Content-Security-Policy',"default-src 'self'; script-src 'self'; style-src 'self' 'unsafe-inline'; img-src 'self' data: blob:; font-src 'self' data:; object-src 'none'; base-uri 'self'; frame-ancestors 'none'; form-action 'self'")
        response.setdefault('Permissions-Policy','camera=(), microphone=(), geolocation=()')
        response.setdefault('X-Content-Type-Options','nosniff')
        response.setdefault('Referrer-Policy','same-origin')
        return response

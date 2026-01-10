from django.shortcuts import render
from django.views.decorators.http import require_http_methods
from .forms import WordLookupForm
from .services import ScrabbleDictionaryService


def index(request):
    """Home page with search form."""
    form = WordLookupForm()
    return render(request, 'frontpage/index.html', {'form': form})


@require_http_methods(["POST"])
def define_word(request):
    """
    Handle word definition requests.
    POST /define/ with 'word' parameter.
    """
    form = WordLookupForm(request.POST)

    if not form.is_valid():
        return render(request, 'frontpage/index.html', {
            'form': form,
            'error': 'Please enter a valid word.'
        })

    word = form.cleaned_data['word']

    # Get client IP
    x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
    if x_forwarded_for:
        ip_address = x_forwarded_for.split(',')[0]
    else:
        ip_address = request.META.get('REMOTE_ADDR', '0.0.0.0')

    # Generate definition
    service = ScrabbleDictionaryService()
    try:
        result = service.get_definition(word, ip_address)
        return render(request, 'frontpage/result.html', {
            'word': word,
            'definition': result['definition'],
            'cached': result['cached'],
            'form': WordLookupForm()
        })
    except ValueError as e:
        return render(request, 'frontpage/index.html', {
            'form': form,
            'error': str(e)
        })
    except Exception as e:
        # Log the actual error for debugging
        import traceback
        traceback.print_exc()

        # Show detailed error in development
        from django.conf import settings
        error_msg = str(e) if settings.DEBUG else 'Something went wrong. Please try again.'

        return render(request, 'frontpage/index.html', {
            'form': form,
            'error': error_msg
        })
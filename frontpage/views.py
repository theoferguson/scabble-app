from django.shortcuts import render, redirect
from django.views.decorators.http import require_http_methods
from .forms import WordLookupForm
from .services import ScrabbleDictionaryService


def clear_history(request):
    """Clear the definition history from session."""
    if 'definitions' in request.session:
        del request.session['definitions']
    return redirect('frontpage:index')


def index(request):
    """Home page with search form and definition history."""
    # Get definition history from session
    definitions = request.session.get('definitions', [])

    form = WordLookupForm()
    return render(request, 'frontpage/index.html', {
        'form': form,
        'definitions': definitions
    })


@require_http_methods(["POST"])
def define_word(request):
    """
    Handle word definition requests.
    POST /define/ with 'word' parameter.
    """
    form = WordLookupForm(request.POST)

    # Get existing definitions from session
    definitions = request.session.get('definitions', [])

    if not form.is_valid():
        return render(request, 'frontpage/index.html', {
            'form': form,
            'error': 'Please enter a valid word.',
            'definitions': definitions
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

        # Add new definition to the beginning of the list (most recent first)
        new_definition = {
            'word': word,
            'definition': result['definition'],
            'cached': result['cached']
        }
        definitions.insert(0, new_definition)

        # Store in session (limit to last 10 for memory)
        request.session['definitions'] = definitions[:10]

        # Return to same page with updated history
        return render(request, 'frontpage/index.html', {
            'form': WordLookupForm(),  # Fresh form
            'definitions': definitions,
            'success': True
        })

    except ValueError as e:
        return render(request, 'frontpage/index.html', {
            'form': form,
            'error': str(e),
            'definitions': definitions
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
            'error': error_msg,
            'definitions': definitions
        })
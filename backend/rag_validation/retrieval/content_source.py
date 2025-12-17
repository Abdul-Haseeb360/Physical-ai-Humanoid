from typing import List, Dict, Any
import requests
from urllib.parse import urljoin, urlparse
from bs4 import BeautifulSoup
import time
from rag_validation.models.book_content import BookContent
from rag_validation.utils.metrics import calculate_checksum


class ContentSourceRetriever:
    """Class to retrieve content from source (Docusaurus site)"""

    def __init__(self, base_url: str = None):
        """
        Initialize the content source retriever
        :param base_url: Base URL of the Docusaurus site
        """
        self.base_url = base_url
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'RAG-Validation-Tool/1.0'
        })

    def retrieve_content_from_url(self, url: str) -> BookContent:
        """
        Retrieve content from a specific URL
        """
        try:
            response = self.session.get(url, timeout=30)  # Add timeout
            response.raise_for_status()

            # Parse HTML content
            try:
                soup = BeautifulSoup(response.content, 'html.parser')
            except Exception as parse_error:
                print(f"Error parsing HTML from {url}: {parse_error}")
                # Create minimal content object with error information
                error_content = f"Error parsing content from {url}: {parse_error}"
                checksum = calculate_checksum(error_content)
                metadata = {
                    'title': f'Error parsing {url}',
                    'url': url,
                    'retrieval_timestamp': time.time(),
                    'parse_error': str(parse_error)
                }

                return BookContent(
                    content_id=url,
                    source_url=url,
                    content_text=error_content,
                    metadata=metadata,
                    ingestion_timestamp=None,
                    checksum=checksum
                )

            # Extract text content (remove script and style elements)
            for script in soup(["script", "style"]):
                script.decompose()

            # Get text content
            text_content = soup.get_text(separator=' ', strip=True)

            # Handle empty content
            if not text_content.strip():
                print(f"Warning: Empty content retrieved from {url}")
                text_content = f"Empty content from {url}"

            # Create metadata
            metadata = {
                'title': soup.title.string if soup.title and soup.title.string else '',
                'url': url,
                'retrieval_timestamp': time.time(),
                'response_status_code': response.status_code,
                'content_length': len(text_content)
            }

            # Calculate checksum
            checksum = calculate_checksum(text_content)

            # Create BookContent object
            content = BookContent(
                content_id=url,  # Using URL as ID for now
                source_url=url,
                content_text=text_content,
                metadata=metadata,
                ingestion_timestamp=None,  # Will be set when ingested
                checksum=checksum
            )

            return content
        except requests.exceptions.Timeout:
            print(f"Timeout error retrieving content from {url}")
            error_content = f"Timeout error retrieving content from {url}"
            checksum = calculate_checksum(error_content)
            metadata = {
                'title': f'Timeout error {url}',
                'url': url,
                'retrieval_timestamp': time.time(),
                'error_type': 'timeout'
            }

            return BookContent(
                content_id=url,
                source_url=url,
                content_text=error_content,
                metadata=metadata,
                ingestion_timestamp=None,
                checksum=checksum
            )
        except requests.exceptions.RequestException as e:
            print(f"Request error retrieving content from {url}: {e}")
            error_content = f"Request error retrieving content from {url}: {str(e)}"
            checksum = calculate_checksum(error_content)
            metadata = {
                'title': f'Request error {url}',
                'url': url,
                'retrieval_timestamp': time.time(),
                'error_type': 'request_error',
                'error_details': str(e)
            }

            return BookContent(
                content_id=url,
                source_url=url,
                content_text=error_content,
                metadata=metadata,
                ingestion_timestamp=None,
                checksum=checksum
            )
        except Exception as e:
            print(f"Error retrieving content from {url}: {e}")
            error_content = f"Error retrieving content from {url}: {str(e)}"
            checksum = calculate_checksum(error_content)
            metadata = {
                'title': f'Error {url}',
                'url': url,
                'retrieval_timestamp': time.time(),
                'error_type': 'general_error',
                'error_details': str(e)
            }

            return BookContent(
                content_id=url,
                source_url=url,
                content_text=error_content,
                metadata=metadata,
                ingestion_timestamp=None,
                checksum=checksum
            )

    def retrieve_content_from_urls(self, urls: List[str]) -> List[BookContent]:
        """
        Retrieve content from multiple URLs
        """
        contents = []
        for url in urls:
            try:
                content = self.retrieve_content_from_url(url)
                contents.append(content)
            except Exception as e:
                print(f"Failed to retrieve content from {url}: {e}")
                continue  # Continue with other URLs

        return contents

    def retrieve_content_from_docusaurus_site(self, site_url: str) -> List[BookContent]:
        """
        Retrieve all content from a Docusaurus site by crawling it
        """
        # First, get the main page to find links
        try:
            response = self.session.get(site_url)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, 'html.parser')

            # Find all links within the site
            links = set()
            for link in soup.find_all('a', href=True):
                href = link['href']
                full_url = urljoin(site_url, href)

                # Only include URLs from the same domain
                if urlparse(full_url).netloc == urlparse(site_url).netloc:
                    # Filter for likely content pages
                    if full_url.endswith(('.html', '/')) and not full_url.endswith('/'):
                        links.add(full_url)
                    elif not any(full_url.endswith(ext) for ext in ['.css', '.js', '.png', '.jpg', '.jpeg', '.gif', '.pdf']):
                        links.add(full_url)

            # Retrieve content from each link
            contents = []
            for link in links:
                try:
                    content = self.retrieve_content_from_url(link)
                    contents.append(content)
                except Exception as e:
                    print(f"Failed to retrieve content from {link}: {e}")
                    continue

            return contents
        except Exception as e:
            print(f"Error crawling Docusaurus site {site_url}: {e}")
            return []

    def retrieve_content_by_sitemap(self, sitemap_url: str) -> List[BookContent]:
        """
        Retrieve content from a sitemap URL
        """
        try:
            response = self.session.get(sitemap_url)
            response.raise_for_status()

            # Parse sitemap XML
            soup = BeautifulSoup(response.content, 'xml')
            urls = []

            # Look for <url><loc> elements in sitemap
            for loc in soup.find_all('loc'):
                urls.append(loc.text.strip())

            # Retrieve content from each URL in sitemap
            contents = []
            for url in urls:
                try:
                    content = self.retrieve_content_from_url(url)
                    contents.append(content)
                except Exception as e:
                    print(f"Failed to retrieve content from {url}: {e}")
                    continue

            return contents
        except Exception as e:
            print(f"Error retrieving content from sitemap {sitemap_url}: {e}")
            return []
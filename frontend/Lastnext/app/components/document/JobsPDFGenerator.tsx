// ./app/components/document/JobsPDFGenerator.tsx
// Note: @react-pdf/renderer only supports JPG, JPEG, PNG, and GIF image formats
// WebP, AVIF, and other modern formats will be automatically converted to JPEG for PDF compatibility
import React from 'react';
import { Document, Page, Text, View, StyleSheet, Image, Font } from '@react-pdf/renderer';
import { Job, TabValue, FILTER_TITLES } from '@/app/lib/types';



// ✅ Register Thai font (Sarabun)
Font.register({
  family: 'Sarabun',
  fonts: [
    { src: '/fonts/Sarabun-Regular.ttf', fontWeight: 'normal' },
    { src: '/fonts/Sarabun-Bold.ttf', fontWeight: 'bold' },
  ],
});

interface JobsPDFDocumentProps {
  jobs: Job[];
  filter: TabValue;
  selectedProperty?: string | null;
  propertyName?: string;
  topics?: any[];
  onTopicChange?: (topicId: string) => void;
  includeDetails?: boolean;
  includeImages?: boolean;
  includeStatistics?: boolean;
  reportTitle?: string;
}

const styles = StyleSheet.create({
  page: {
    padding: 20,
    backgroundColor: '#ffffff',
    fontFamily: 'Sarabun',
  },
  header: {
    marginBottom: 20,
    borderBottomWidth: 2,
    borderColor: '#1e40af',
    paddingBottom: 15,
  },
  headerText: {
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 8,
    color: '#1e40af',
    textAlign: 'center',
  },
  subHeaderText: {
    fontSize: 14,
    marginBottom: 5,
    color: '#374151',
    textAlign: 'center',
  },
  metadata: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    marginBottom: 15,
    padding: 10,
    backgroundColor: '#f9fafb',
    borderRadius: 5,
  },
  metadataItem: {
    fontSize: 10,
    color: '#6b7280',
  },
  statistics: {
    flexDirection: 'row',
    justifyContent: 'space-around',
    marginBottom: 20,
    padding: 15,
    backgroundColor: '#f0f9ff',
    borderRadius: 8,
  },
  statItem: {
    alignItems: 'center',
    flex: 1,
  },
  statNumber: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#1e40af',
    marginBottom: 5,
  },
  statLabel: {
    fontSize: 10,
    color: '#6b7280',
    textAlign: 'center',
  },
  jobRow: {
    flexDirection: 'row',
    borderBottomWidth: 1,
    borderColor: '#e5e7eb',
    paddingVertical: 12,
    paddingHorizontal: 8,
    minHeight: 100,
    maxHeight: 150,
    marginBottom: 8,
    break: false,
    backgroundColor: '#ffffff',
  },
  jobRowAlternate: {
    backgroundColor: '#f9fafb',
  },
  imageColumn: {
    width: '20%',
    marginRight: 12,
  },
  infoColumn: {
    width: '45%',
    paddingRight: 10,
  },
  statusColumn: {
    width: '35%',
  },
  jobImage: {
    width: '100%',
    height: 80,
    objectFit: 'cover',
    borderRadius: 4,
  },
  label: {
    fontSize: 9,
    color: '#6b7280',
    marginBottom: 2,
    fontWeight: 'bold',
  },
  value: {
    fontSize: 9,
    marginBottom: 4,
    lineHeight: 1.3,
    color: '#111827',
  },
  statusBadge: {
    fontSize: 8,
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 3,
    marginBottom: 4,
    textAlign: 'center',
    fontWeight: 'bold',
  },
  priorityBadge: {
    fontSize: 8,
    paddingHorizontal: 6,
    paddingVertical: 2,
    borderRadius: 3,
    marginBottom: 4,
    textAlign: 'center',
    fontWeight: 'bold',
  },
  dateText: {
    fontSize: 8,
    marginBottom: 3,
    lineHeight: 1.2,
    color: '#6b7280',
  },
  truncatedText: {
    fontSize: 9,
    marginBottom: 4,
    lineHeight: 1.3,
    maxLines: 3,
  },
  sectionHeader: {
    fontSize: 12,
    fontWeight: 'bold',
    marginBottom: 10,
    color: '#1e40af',
    borderBottomWidth: 1,
    borderBottomColor: '#d1d5db',
    paddingBottom: 5,
  },
  footer: {
    position: 'absolute',
    bottom: 20,
    left: 20,
    right: 20,
    textAlign: 'center',
    fontSize: 8,
    color: '#9ca3af',
    borderTopWidth: 1,
    borderTopColor: '#e5e7eb',
    paddingTop: 10,
  },
  pageNumber: {
    position: 'absolute',
    bottom: 20,
    right: 20,
    fontSize: 8,
    color: '#9ca3af',
  },
  noDataMessage: {
    textAlign: 'center',
    fontSize: 14,
    color: '#9ca3af',
    marginTop: 50,
    fontStyle: 'italic',
  },
});

const JobsPDFDocument: React.FC<JobsPDFDocumentProps> = ({ 
  jobs, 
  filter, 
  selectedProperty, 
  propertyName, 
  topics, 
  onTopicChange,
  includeDetails = true,
  includeImages = true,
  includeStatistics = true,
  reportTitle = 'Jobs Report'
}) => {
  const filteredJobs = jobs.filter((job) => {
    if (!selectedProperty) return true;

    return job.property_id === selectedProperty ||
      (job.profile_image?.properties?.some(
        (prop) => String(prop.property_id) === selectedProperty
      )) || false;
  });

  const formatDate = (dateString: string | null) => {
    if (!dateString) return 'N/A';

    return new Date(dateString).toLocaleDateString('en-US', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    });
  };

  const getPriorityColor = (priority: string) => {
    switch (priority?.toLowerCase()) {
      case 'high': return '#dc2626';
      case 'medium': return '#ea580c';
      case 'low': return '#16a34a';
      default: return '#6b7280';
    }
  };

  const getStatusColor = (status: string) => {
    switch (status?.toLowerCase()) {
      case 'completed': return '#16a34a';
      case 'in_progress': return '#2563eb';
      case 'pending': return '#ea580c';
      case 'cancelled': return '#dc2626';
      case 'waiting_sparepart': return '#7c3aed';
      default: return '#6b7280';
    }
  };

  const getUserDisplayName = (user: any): string => {
    if (!user) return 'Unassigned';
    if (typeof user === 'string') return user;
    if (typeof user === 'object') {
      return user.name || user.username || user.displayName || user.email || String(user.id) || 'User';
    }
    return 'User';
  };

  const truncateText = (text: string, maxLength: number = 120): string => {
    if (!text) return '';
    return text.length > maxLength ? text.substring(0, maxLength) + '...' : text;
  };

  // Calculate statistics
  const totalJobs = filteredJobs.length;
  const completedJobs = filteredJobs.filter(job => job.status === 'completed').length;
  const inProgressJobs = filteredJobs.filter(job => job.status === 'in_progress').length;
  const pendingJobs = filteredJobs.filter(job => job.status === 'pending').length;
  const cancelledJobs = filteredJobs.filter(job => job.status === 'cancelled').length;
  const highPriorityJobs = filteredJobs.filter(job => job.priority === 'high').length;

  // Group jobs by status for better organization
  const jobsByStatus = {
    completed: filteredJobs.filter(job => job.status === 'completed'),
    in_progress: filteredJobs.filter(job => job.status === 'in_progress'),
    pending: filteredJobs.filter(job => job.status === 'pending'),
    cancelled: filteredJobs.filter(job => job.status === 'cancelled'),
    waiting_sparepart: filteredJobs.filter(job => job.status === 'waiting_sparepart'),
  };

  // Jobs per page for better pagination
  const jobsPerPage = 6;
  const pageGroups = [];
  for (let i = 0; i < filteredJobs.length; i += jobsPerPage) {
    pageGroups.push(filteredJobs.slice(i, i + jobsPerPage));
  }

  if (filteredJobs.length === 0) {
    return (
      <Document>
        <Page size="A4" style={styles.page}>
          <View style={styles.header}>
            <Text style={styles.headerText}>{reportTitle}</Text>
            <Text style={styles.subHeaderText}>
              {propertyName ? `Property: ${propertyName}` : 'All Properties'}
            </Text>
          </View>
          <Text style={styles.noDataMessage}>No jobs found for the selected criteria.</Text>
        </Page>
      </Document>
    );
  }

  return (
    <Document>
      {pageGroups.map((jobGroup, pageIndex) => (
        <Page key={pageIndex} size="A4" style={styles.page}>
          {/* Header */}
          <View style={styles.header}>
            <Text style={styles.headerText}>{reportTitle}</Text>
            <Text style={styles.subHeaderText}>
              {propertyName ? `Property: ${propertyName}` : 'All Properties'}
            </Text>
            <Text style={styles.subHeaderText}>
              Filter: {FILTER_TITLES[filter] || filter} | Generated: {new Date().toLocaleDateString()}
            </Text>
          </View>

          {/* Statistics Section - Only on first page */}
          {pageIndex === 0 && includeStatistics && (
            <>
              <View style={styles.metadata}>
                <Text style={styles.metadataItem}>Total Jobs: {totalJobs}</Text>
                <Text style={styles.metadataItem}>Filter: {FILTER_TITLES[filter] || filter}</Text>
                <Text style={styles.metadataItem}>Date: {new Date().toLocaleDateString()}</Text>
              </View>
              
              <View style={styles.statistics}>
                <View style={styles.statItem}>
                  <Text style={styles.statNumber}>{completedJobs}</Text>
                  <Text style={styles.statLabel}>Completed</Text>
                </View>
                <View style={styles.statItem}>
                  <Text style={styles.statNumber}>{inProgressJobs}</Text>
                  <Text style={styles.statLabel}>In Progress</Text>
                </View>
                <View style={styles.statItem}>
                  <Text style={styles.statNumber}>{pendingJobs}</Text>
                  <Text style={styles.statLabel}>Pending</Text>
                </View>
                <View style={styles.statItem}>
                  <Text style={styles.statNumber}>{highPriorityJobs}</Text>
                  <Text style={styles.statLabel}>High Priority</Text>
                </View>
              </View>
            </>
          )}

          {/* Jobs List */}
          {jobGroup.map((job, jobIndex) => {
            // Debug logging for image data
            if (includeImages) {
              console.log(`Job ${job.job_id} image data:`, {
                hasImages: !!job.images,
                imagesLength: job.images?.length || 0,
                hasImageUrls: !!job.image_urls,
                imageUrlsLength: job.image_urls?.length || 0,
                firstImage: job.images?.[0],
                firstImageUrl: job.image_urls?.[0]
              });
            }
            
            return (
            <View 
              key={job.job_id} 
              style={[
                styles.jobRow, 
                jobIndex % 2 === 0 ? {} : styles.jobRowAlternate
              ]} 
              wrap={false}
            >
              {/* Image Column */}
              <View style={styles.imageColumn}>
                {includeImages && ((job.images && job.images.length > 0) || (job.image_urls && job.image_urls.length > 0)) ? (
                  (() => {
                    // Get image URL from either images array or image_urls array
                    let imageUrl: string;
                    let imageSource = 'none';
                    
                    console.log('PDF Debug - Available image sources:', {
                      hasImages: !!job.images,
                      imagesLength: job.images?.length || 0,
                      hasImageUrls: !!job.image_urls,
                      imageUrlsLength: job.image_urls?.length || 0,
                      firstImage: job.images?.[0],
                      firstImageUrl: job.image_urls?.[0],
                      jpegPathAvailable: job.images?.[0]?.jpeg_path || 'No JPEG path',
                      jpegPathValue: job.images?.[0]?.jpeg_path
                    });
                    
                    if (job.images && job.images.length > 0) {
                      // Use JobImage object structure
                      imageUrl = job.images[0].image_url;
                      imageSource = 'job.images[0].image_url';
                      console.log('PDF Debug - Using image from job.images:', imageUrl);
                    } else if (job.image_urls && job.image_urls.length > 0) {
                      // Use direct string array
                      imageUrl = job.image_urls[0];
                      imageSource = 'job.image_urls[0]';
                      console.log('PDF Debug - Using image from job.image_urls:', imageUrl);
                    } else {
                      console.log('PDF Debug - No images found in either source');
                      return (
                        <View style={[styles.jobImage, { backgroundColor: '#f3f4f6', justifyContent: 'center', alignItems: 'center' }]}>
                          <Text style={{ fontSize: 8, color: '#9ca3af' }}>No Image</Text>
                        </View>
                      );
                    }
                    
                    // For PDF generation, we need absolute URLs
                    // Since the image URLs have already been processed by fixJobImageUrls,
                    // they should already have the /media/ prefix
                    if (imageUrl && !imageUrl.startsWith('http')) {
                      // Try to use the environment variable first, then fallback to localhost
                      const baseUrl = process.env.NEXT_PUBLIC_MEDIA_URL || 'http://localhost:8000';
                      
                      console.log('PDF Environment Variables:', {
                        NEXT_PUBLIC_MEDIA_URL: process.env.NEXT_PUBLIC_MEDIA_URL,
                        NODE_ENV: process.env.NODE_ENV,
                        baseUrl: baseUrl
                      });
                      console.log('PDF Image URL (relative):', imageUrl);
                      
                      // The image URL should already have /media/ prefix from fixJobImageUrls
                      // Just add the base URL to make it absolute
                      imageUrl = `${baseUrl}${imageUrl}`;
                    }
                    
                    // For PDF generation, prioritize JPEG versions when available
                    // @react-pdf/renderer only supports JPG, JPEG, PNG, and GIF
                    if (job.images && job.images.length > 0 && job.images[0]?.jpeg_path) {
                      console.log('PDF Debug - JPEG path available, using JPEG version for PDF generation');
                      const jpegUrl = (process.env.NEXT_PUBLIC_MEDIA_URL || 'http://localhost:8000') + job.images[0].jpeg_path;
                      imageUrl = jpegUrl;
                      console.log('PDF Debug - Switched to JPEG URL:', jpegUrl);
                    } else {
                      // Check if the image format is supported by @react-pdf/renderer
                      const imageExtension = imageUrl.split('.').pop()?.toLowerCase();
                      const supportedFormats = ['jpg', 'jpeg', 'png', 'gif'];
                      
                      if (imageExtension && !supportedFormats.includes(imageExtension)) {
                        console.error(`PDF ERROR: Unsupported image format: ${imageExtension.toUpperCase()}`);
                        console.error(`PDF ERROR: @react-pdf/renderer only supports: ${supportedFormats.join(', ').toUpperCase()}`);
                        
                        // Return a placeholder for unsupported formats
                        return (
                          <View style={[styles.jobImage, { backgroundColor: '#f3f4f6', justifyContent: 'center', alignItems: 'center' }]}>
                            <Text style={{ fontSize: 8, color: '#ef4444', textAlign: 'center' }}>
                              Unsupported format: {imageExtension.toUpperCase()}
                            </Text>
                            <Text style={{ fontSize: 6, color: '#9ca3af', textAlign: 'center' }}>
                              Convert to JPEG/PNG
                            </Text>
                          </View>
                        );
                      }
                    }
                    
                    console.log('PDF Debug - Final image processing:', {
                      originalUrl: job.images[0]?.image_url || job.image_urls[0],
                      processedUrl: imageUrl,
                      finalUrl: imageUrl,
                      imageFormat: imageExtension,
                      imageSource: imageSource,
                      supportedFormats: supportedFormats.join(', ')
                    });
                    
                    return (
                      <Image
                        src={imageUrl}
                        style={styles.jobImage}
                        cache={false}
                      />
                    );
                  })()
                ) : (
                  <View style={[styles.jobImage, { backgroundColor: '#f3f4f6', justifyContent: 'center', alignItems: 'center' }]}>
                    <Text style={{ fontSize: 8, color: '#9ca3af' }}>No Image</Text>
                  </View>
                )}
              </View>

              {/* Information Column */}
              <View style={styles.infoColumn}>
                <Text style={styles.label}>Job ID:</Text>
                <Text style={styles.value}>{job.job_id}</Text>
                
                <Text style={styles.label}>Title:</Text>
                <Text style={styles.value}>{truncateText(job.title || 'No Title')}</Text>
                
                <Text style={styles.label}>Description:</Text>
                <Text style={styles.value}>{truncateText(job.description || 'No description')}</Text>
                
                {includeDetails && job.remarks && (
                  <>
                    <Text style={styles.label}>Remarks:</Text>
                    <Text style={styles.value}>{truncateText(job.remarks, 80)}</Text>
                  </>
                )}
                
                <Text style={styles.label}>Assigned To:</Text>
                <Text style={styles.value}>{getUserDisplayName(job.user)}</Text>
              </View>

              {/* Status Column */}
              <View style={styles.statusColumn}>
                <Text style={styles.label}>Status:</Text>
                <View style={[styles.statusBadge, { backgroundColor: getStatusColor(job.status) + '20', color: getStatusColor(job.status) }]}>
                  <Text style={[styles.statusBadge, { backgroundColor: 'transparent', color: getStatusColor(job.status) }]}>
                    {job.status?.replace('_', ' ').toUpperCase() || 'UNKNOWN'}
                  </Text>
                </View>
                
                <Text style={styles.label}>Priority:</Text>
                <View style={[styles.priorityBadge, { backgroundColor: getPriorityColor(job.priority) + '20', color: getPriorityColor(job.priority) }]}>
                  <Text style={[styles.priorityBadge, { backgroundColor: 'transparent', color: getPriorityColor(job.priority) }]}>
                    {job.priority?.toUpperCase() || 'NORMAL'}
                  </Text>
                </View>
                
                <Text style={styles.label}>Created:</Text>
                <Text style={styles.dateText}>{formatDate(job.created_at)}</Text>
                
                {job.completed_at && (
                  <>
                    <Text style={styles.label}>Completed:</Text>
                    <Text style={styles.dateText}>{formatDate(job.completed_at)}</Text>
                  </>
                )}
                
                {includeDetails && job.rooms && job.rooms.length > 0 && (
                  <>
                    <Text style={styles.label}>Location:</Text>
                    <Text style={styles.value}>
                      {job.rooms.map(room => room.name).join(', ')}
                    </Text>
                  </>
                )}
              </View>
            </View>
          );
        })}

          {/* Footer */}
          <View style={styles.footer} fixed>
            <Text>Generated by Facility Management System | {new Date().toLocaleDateString()}</Text>
          </View>

          {/* Page Number */}
          <Text 
            style={styles.pageNumber} 
            render={({ pageNumber, totalPages }) => `Page ${pageNumber} of ${totalPages}`} 
            fixed 
          />
        </Page>
      ))}
    </Document>
  );
};

export default JobsPDFDocument;

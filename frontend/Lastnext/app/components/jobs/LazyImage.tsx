'use client';
import Image from 'next/image';
import React, { useMemo } from 'react';

interface LazyImageProps {
  src: string | null | undefined;
  alt: string;
  className?: string;
  onError?: () => void;
  placeholder?: string;
}

export const LazyImage: React.FC<LazyImageProps> = ({ src, alt, className, onError, placeholder }) => {
  const safeSrc = useMemo(() => (typeof src === 'string' && src.length > 0 ? src : placeholder ?? null), [src, placeholder]);
  const isOwnDomain = safeSrc?.includes('pcms.live');

  if (!safeSrc) return <div className={className}>No image</div>;

  return (
    <Image
      src={safeSrc}
      alt={alt}
      className={className}
      width={0}
      height={0}
      sizes="100vw"
      style={{ width: '100%', height: 'auto' }}
      loading="lazy"
      unoptimized={!!isOwnDomain}
      onError={() => {
        console.error(`Failed to load image: ${safeSrc}`);
        onError?.();
      }}
    />
  );
};
